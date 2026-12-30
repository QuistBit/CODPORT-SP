from pathlib import Path
import shutil
w=Path("build/native-game-runtime/iteration-0388")
old=w/"candidate-src"
dst=w/"audit-src"
assert not dst.exists()
shutil.copytree(old,dst)
p=dst/"src/game/cod1_gsc/gsc_session.c"
s=p.read_text(encoding="utf-8")
a="int gsc_session_prepare_runtime("
assert s.count(a)==1
audit='''/* Private entry diagnostic. Runs only after an ordinary rejection.
 * Receipts describe bind sites, including sites not reached in play. */
extern void G_Printf(const char *,...);
typedef struct { unsigned count, sites; char names[64][128]; } EntryReceiverAudit;
static int SessionEntryReceiverAudit(void *opaque, const GscLinkAuditSite *site) {
    EntryReceiverAudit *audit = opaque;
    unsigned n;
    if (site->requested_module[0] || !(site->issues & GSC_LINK_ISSUE_RECEIVER) ||
        (site->site_kind != GSC_LINK_RECEIVER_CALL &&
         site->site_kind != GSC_LINK_RECEIVER_EXPRESSION &&
         site->site_kind != GSC_LINK_RECEIVER_THREAD))
        return 1;
    ++audit->sites;
    for (n = 0; n < audit->count; ++n)
        if (!strcmp(audit->names[n],site->name))
            return 1;
    if (audit->count == sizeof(audit->names)/sizeof(audit->names[0]))
        return 1;
    memcpy(audit->names[audit->count++],site->name,sizeof(site->name));
    G_Printf("[Entry receiver audit] %s module=%s line=%d argc=%d kind=%d\\n",
             site->name,site->source_module,site->line,site->argc,site->site_kind);
    return 1;
}

'''
s=s.replace(a,audit+a,1)
a='    if (!s->runtime) return session_failed(s, why[0] ? why : "GSC runtime preflight failed", err, cap);'
b='''    if (!s->runtime) {
        if (strstr(why,"unsupported receiver method/thread")) {
            EntryReceiverAudit audit = {0};
            GscLinkAuditSummary summary;
            if (gsc_program_audit_links(s->program,s->view.module,SessionEntryReceiverAudit,
                                        &audit,&summary,NULL,0))
                G_Printf("[Entry receiver audit] modules=%d functions=%d unresolved_sites=%u methods_shown=%u\\n",
                         summary.modules,summary.functions,audit.sites,audit.count);
        }
        return session_failed(s, why[0] ? why : "GSC runtime preflight failed", err, cap);
    }'''
assert s.count(a)==1
p.write_text(s.replace(a,b,1),encoding="utf-8",newline="\n")
