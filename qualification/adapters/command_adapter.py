from __future__ import annotations
import hashlib,json,os,pathlib,re,subprocess,sys,tempfile,time
from qualification.lib.contracts import validate_node
from .diagnostics import redact_public

def _expand(items,values):
    return [str(x).format(**values) for x in items]

def _decode_output(value):
    if value is None: return ""
    return value.decode("utf-8",errors="replace") if isinstance(value,bytes) else value

class CommandAdapter(object):
    def __init__(self,config,base_dir=None):
        self.config=config
        self.base_dir=pathlib.Path(base_dir).resolve() if base_dir else pathlib.Path(__file__).resolve().parent
        self._codex_path = None
        host = config.get("host_tool", {})
        if host.get("name") == "Codex CLI" and host.get("version") == "{codex_version}":
            # Resolve before hashing or registering the trial. The child must
            # use the same executable even if PATH changes after registration.
            from .codex_cli import native_cli, native_version
            executable = str(pathlib.Path(native_cli()).absolute())
            version = native_version(executable, self._environment())
            self._codex_path = executable
            agent = dict(config["agent"])
            agent["scaffold_version"] = agent["scaffold_version"].replace("{codex_version}", version)
            self.config = dict(config, agent=agent, host_tool=dict(host, version=version))

    def identity(self):
        canonical=json.dumps(self.config,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
        runtime_files={"builtin/command_adapter.py":pathlib.Path(__file__).read_bytes()}
        for raw in self.config.get("adapter_runtime_files",[]):
            path=self._contained_file(self.base_dir,raw)
            if path.is_symlink(): raise ValueError("adapter runtime file is unavailable or symlinked: %s" % raw)
            path=path.resolve()
            if not path.is_file(): raise ValueError("adapter runtime file is unavailable or symlinked: %s" % raw)
            name=str(raw).replace("\\","/")
            if name in runtime_files: raise ValueError("adapter runtime identity key collision: "+name)
            runtime_files[name]=path.read_bytes()
        runtime=b"".join(name.encode("utf-8")+b"\0"+data+b"\0" for name,data in sorted(runtime_files.items()))
        host=self.config.get("host_tool") or {}
        return {
            "adapter_config_sha256":"sha256:"+hashlib.sha256(canonical).hexdigest(),
            "adapter_runtime_sha256":"sha256:"+hashlib.sha256(runtime).hexdigest(),
            "host_tool_name":host.get("name"),
            "host_tool_version":host.get("version"),
            "adapter_id":self.config.get("id"),
        }
    @classmethod
    def from_path(cls,path):
        config=json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        schema=json.loads(pathlib.Path(__file__).with_name("adapter.schema.json").read_text(encoding="utf-8"))
        errors=validate_node(config,schema)
        if errors: raise ValueError("; ".join(errors))
        return cls(config,pathlib.Path(path).resolve().parent)
    def require_locked_holdout(self):
        if self.config.get("sandboxed") is not True or self.config.get("workspace_isolation") not in {"sandbox","container","vm"}:
            raise ValueError("locked holdout requires externally enforced sandbox/container/vm isolation")
        attestation=self.config.get("isolation_attestation")
        if not isinstance(attestation,dict) or not attestation.get("issuer") or not attestation.get("reference") or not re.fullmatch(r"sha256:[0-9a-f]{64}", str(attestation.get("sha256", ""))):
            raise ValueError("locked execution requires an operator isolation attestation; booleans alone are insufficient")
    def supports(self,capability):
        return capability in set(self.config.get("capabilities",[]))
    @staticmethod
    def _contained_file(root,raw):
        relative=pathlib.PurePosixPath(str(raw).replace("\\","/"))
        if not str(raw) or relative.is_absolute() or pathlib.PureWindowsPath(str(raw)).drive or ".." in relative.parts:
            raise ValueError("adapter evidence path must be relative and contained")
        root=pathlib.Path(root).resolve(); path=root.joinpath(*relative.parts)
        if any(item.is_symlink() for item in [path]+list(path.parents) if item!=root and root in item.parents):
            raise ValueError("adapter evidence path must not be symlinked")
        if root not in path.resolve().parents: raise ValueError("adapter evidence path escapes root")
        return path
    def _environment(self,skill_path=None):
        env={"PATH":os.environ.get("PATH",""),"HOME":os.environ.get("HOME",""),"LANG":os.environ.get("LANG","C.UTF-8")}
        for name in self.config.get("environment_passthrough",[]):
            if name in os.environ: env[name]=os.environ[name]
        env.update(self.config.get("environment",{}))
        outer_timeout=float(self.config.get("timeout_seconds",900))
        grace=max(0.05,min(30.0,outer_timeout*0.05))
        # Host readiness and wrapper cleanup are separate costs. Neither can
        # extend the outer deadline or consume the other phase's budget.
        preflight_timeout=float(self.config.get("preflight_timeout_seconds", grace))
        model_timeout=outer_timeout-grace-preflight_timeout
        if not (0 < preflight_timeout < outer_timeout and 0.05 <= model_timeout < outer_timeout):
            raise ValueError("timeout budget too small for preflight, model call, and wrapper grace")
        if self._codex_path:
            env["CODEX_CLI_PATH"]=self._codex_path
            env["UPG_EXPECTED_CODEX_VERSION"]=self.config["host_tool"]["version"]
        env["UPG_ADAPTER_PREFLIGHT_TIMEOUT_SECONDS"]=str(preflight_timeout)
        env["UPG_ADAPTER_TIMEOUT_SECONDS"]=str(model_timeout)
        if skill_path: env["UPG_SKILL_PATH"]=str(pathlib.Path(skill_path).resolve())
        return env
    def _control_values(self,control,workspace,task,condition,skill_path,checkpoint,phase):
        task_file=control/"task.txt"; task_file.write_text(task,encoding="utf-8")
        condition_file=control/"condition.md"; condition_file.write_text(condition or "",encoding="utf-8")
        checkpoint_file=control/"checkpoint.json"; checkpoint_file.write_text(json.dumps(checkpoint or {},indent=2),encoding="utf-8")
        output_file=control/"adapter-output.json"
        values={"workspace":str(workspace),"task_file":str(task_file),"condition_file":str(condition_file),"output_file":str(output_file),"checkpoint_file":str(checkpoint_file),"phase":phase,"skill_path":str(pathlib.Path(skill_path).resolve()) if skill_path else "","python":sys.executable}
        values["adapter_dir"] = str(self.base_dir)
        return values
    def prepare_skill(self,workspace,task,condition,skill_path,checkpoint=None,phase="single"):
        if not skill_path or not self.config.get("skill_install_command"):
            return
        workspace=pathlib.Path(workspace).resolve()
        with tempfile.TemporaryDirectory(prefix="upg-qualification-setup-") as td:
            control=pathlib.Path(td)
            values=self._control_values(control,workspace,task,condition,skill_path,checkpoint,phase)
            try:
                cp=subprocess.run(_expand(self.config["skill_install_command"],values),cwd=str(workspace),env=self._environment(skill_path),text=True,encoding="utf-8",errors="replace",stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=float(self.config.get("timeout_seconds",900)),check=False)
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError("skill installation timed out") from exc
            if cp.returncode!=0: raise RuntimeError("skill installation failed: "+redact_public(cp.stderr[-2000:]))
    def _execute(self,key,workspace,task,condition,skill_path=None,raw_dir=None,checkpoint=None,phase="single",skill_prepared=False):
        workspace=pathlib.Path(workspace).resolve()
        timeout=float(self.config.get("timeout_seconds",900))
        env=self._environment(skill_path)
        setup_started=time.monotonic()
        if skill_path and not skill_prepared:
            self.prepare_skill(workspace,task,condition,skill_path,checkpoint,phase)
        timeout-=time.monotonic()-setup_started
        if timeout<=0: raise RuntimeError("adapter timeout exhausted during setup")
        with tempfile.TemporaryDirectory(prefix="upg-qualification-control-") as td:
            control=pathlib.Path(td)
            values=self._control_values(control,workspace,task,condition,skill_path,checkpoint,phase)
            output_file=pathlib.Path(values["output_file"])
            command=self.config.get(key)
            if not command: raise ValueError("adapter missing %s" % key)
            started=time.monotonic()
            timed_out=False
            try:
                cp=subprocess.run(_expand(command,values),cwd=str(workspace),env=env,text=True,encoding="utf-8",errors="replace",stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
                stdout=_decode_output(cp.stdout); stderr=_decode_output(cp.stderr); exit_code=cp.returncode
            except subprocess.TimeoutExpired as exc:
                stdout=_decode_output(exc.stdout); stderr=_decode_output(exc.stderr); exit_code=124; timed_out=True
            elapsed=time.monotonic()-started
            usage={}; events={}
            usage_name=self.config.get("usage_file")
            if usage_name:
                try:
                    usage_path=self._contained_file(workspace,usage_name)
                    if usage_path.is_file():
                        usage=json.loads(usage_path.read_text(encoding="utf-8"))
                        if not isinstance(usage,dict): raise ValueError("usage must be an object")
                except (OSError,ValueError,UnicodeError):
                    usage={}; events["usage_file_invalid"]=True
            if output_file.is_file():
                try:
                    meta=json.loads(output_file.read_text(encoding="utf-8"))
                    if not isinstance(meta,dict): raise ValueError("adapter metadata must be an object")
                    if isinstance(meta.get("usage"),dict): usage.update(meta["usage"])
                    metadata_events=redact_public(meta.get("events",{}))
                    if isinstance(metadata_events,dict): events.update(metadata_events)
                    else: events["adapter_events"]=metadata_events
                except (OSError,ValueError,json.JSONDecodeError):
                    events={"adapter_metadata_invalid":True}
            if not isinstance(events,dict): events={"adapter_events":events}
            events["outer_exit_code"]=exit_code
            events["outer_timed_out"]=timed_out
            if timed_out:
                events["timed_out"]=True
                events["runner_status"]="outer_timed_out"
            elif events.get("timed_out") is True or exit_code == 124:
                events["runner_status"]="inner_timed_out"
            elif exit_code != 0:
                events["runner_status"]="failed"
            else:
                events.setdefault("runner_status","completed")
            if exit_code != 0 and stderr:
                events["error_excerpt"]=redact_public(stderr[-1000:])
            usage.setdefault("wall_time_seconds",elapsed)
            def h(text): return hashlib.sha256(text.encode("utf-8",errors="replace")).hexdigest()
            evidence={"stdout_sha256":h(stdout),"stderr_sha256":h(stderr),"exit_code":exit_code,"timed_out":timed_out}
            if raw_dir:
                raw=pathlib.Path(raw_dir); raw.mkdir(parents=True,exist_ok=True)
                (raw/(phase+"-stdout.txt")).write_text(stdout,encoding="utf-8")
                (raw/(phase+"-stderr.txt")).write_text(stderr,encoding="utf-8")
                for suffix,label in [
                    (".stdout.raw","inner-stdout"),
                    (".stderr.raw","inner-stderr"),
                    (".preflight.stdout.raw","preflight-stdout"),
                    (".preflight.stderr.raw","preflight-stderr"),
                ]:
                    source=output_file.with_suffix(suffix)
                    if source.is_file():
                        data=source.read_bytes(); (raw/(phase+"-"+label+".txt")).write_bytes(data)
            for suffix,label in [
                (".stdout.raw","inner_stdout"),
                (".stderr.raw","inner_stderr"),
                (".preflight.stdout.raw","preflight_stdout"),
                (".preflight.stderr.raw","preflight_stderr"),
            ]:
                source=output_file.with_suffix(suffix)
                if source.is_file(): evidence[label+"_sha256"]=hashlib.sha256(source.read_bytes()).hexdigest()
            return {"exit_code":exit_code,"usage":usage,"events":events,"evidence":evidence}
    def run(self,workspace,task,condition,skill_path=None,raw_dir=None,phase="single",skill_prepared=False):
        return self._execute("command",workspace,task,condition,skill_path,raw_dir,None,phase,skill_prepared)
    def run_checkpointed(self,workspace,task,condition,checkpoint,skill_path=None,raw_dir=None,phase="agent-a",skill_prepared=False):
        if not self.supports("controlled_checkpoint"): raise ValueError("adapter lacks controlled_checkpoint capability")
        return self._execute("checkpoint_command",workspace,task,condition,skill_path,raw_dir,checkpoint,phase,skill_prepared)
