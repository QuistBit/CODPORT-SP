from pathlib import Path
w=Path(__file__).resolve().parent
o=w/"item-control"
o.mkdir(exist_ok=True)
(o/"dependencies").mkdir(exist_ok=True)
factory=(w/"gsc_declaration_namespace_factory.inc").read_text(encoding="utf-8")
factory=factory[factory.index("static GscSession *make_session("):]
factory=factory.replace("ReferenceLookup,record,ReferenceValidate","lookup,record,ItemValidate,ItemSpawn,ItemFlagSpawn")
(o/"gsc_declaration_namespace_factory.inc").write_text(factory,encoding="utf-8",newline="\n")
(o/"gsc_declaration_namespace_build.h").write_bytes((w/"gsc_declaration_namespace_build.h").read_bytes())
