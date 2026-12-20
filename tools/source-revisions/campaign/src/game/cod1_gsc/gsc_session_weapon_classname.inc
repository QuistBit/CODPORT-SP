int gsc_session_select_weapon_classname(GscSession*s,const GscWeaponClassnameHost*input,char*error,size_t cap){
 GscWeaponClassnameHost h;
 if((cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 if(!s||!input)return session_reject(error,cap,"weapon classname selection requires Session/provider");h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->weapon_classname_enabled||!s->names_enabled||!s->scalar_switch_enabled||!h.query)
  return session_leave_rejected(s,"weapon classname requires idle named scalar Session",error,cap);
 if(memcmp(input,&h,sizeof(h)))return session_leave_rejected(s,"weapon classname provider changed",error,cap);
 s->weapon_classname=h;s->weapon_classname_enabled=1;s->busy=0;return 1;
}
/* A selected GAME registry uses the active host frame. The VM's timestamp
 * and its R237 scheduling bucket stay relative to the Session. */
int gsc_session_select_game_weapon_classname(GscSession *s, const GscWeaponClassnameHost *backend,
        char *error, size_t cap) {
    if (!gsc_session_select_weapon_classname(s, backend, error, cap)) return 0;
    s->weapon_classname_host_time = 1;
    return 1;
}

typedef struct {
    SessionPlayerLease base;
    GscWeaponClassnameHost host;
    GscRuntime *runtime;
    int logical, physical, checking, expired;
} SessionClassnameFrame;

static int session_classname_scope(const SessionClassnameFrame *f) {
    const GscSession *s = f->base.session;
    return !f->expired && s && s->busy && !s->abort_requested && s->runtime == f->runtime &&
        s->weapon_classname_enabled && s->weapon_classname_host_time &&
        s->weapon_classname.user == f->host.user && s->weapon_classname.query == f->host.query &&
        s->view.last_host_ms == f->physical &&
        gsc_session_running_at(s, f->base.id, f->logical, f->physical);
}

static int session_classname_current(void *p) {
    SessionClassnameFrame *f = p;
    int ok;
    if (!f) return 0;
    if (f->checking || !session_classname_scope(f)) {
        f->expired = 1;
        return 0;
    }
    f->checking = 1;
    ok = session_player_current(&f->base) && session_classname_scope(f);
    f->checking = 0;
    if (!ok) f->expired = 1;
    return ok;
}

static int session_weapon_classname(void *user, const char *input, int now, GscWeaponClassnameResult *out,
    char *error, size_t cap, int (*current)(void *), void *ctx) {
    GscSession *s = user;
    SessionClassnameFrame frame = {0};
    GscWeaponClassnameResult result;
    char name[128], expected[128];
    int ok, forward = now, (*check)(void *) = session_player_current;
    void *cookie = &frame.base;
    if (!s || !input || !out || !current || !s->weapon_classname_enabled || !memchr(input, 0, 128) ||
        session_animation_namespace_private(s, input, 128) ||
        session_animation_namespace_private(s, out, sizeof(*out)) ||
        session_animation_namespace_private(s, error, cap) ||
        session_animation_namespace_overlap(input, 128, out, sizeof(*out)) ||
        session_animation_namespace_overlap(input, 128, error, cap) ||
        session_animation_namespace_overlap(out, sizeof(*out), error, cap)) return 0;
    frame.base.session = s;
    frame.base.id = s->view.session_id;
    frame.base.current = current;
    frame.base.context = ctx;
    frame.host = s->weapon_classname;
    if (s->weapon_classname_host_time) {
        if (!s->runtime || !frame.base.id || s->view.last_host_ms < 0 ||
            s->view.last_host_ms > INT_MAX) return 0;
        frame.runtime = s->runtime;
        frame.logical = now;
        forward = frame.physical = (int)s->view.last_host_ms;
        check = session_classname_current;
        cookie = &frame;
    }
    if (!check(cookie) || now != s->view.logical_ms) return 0;
    memcpy(name, input, sizeof(name));
    memcpy(expected, input, sizeof(expected));
    memset(&result, 0xff, sizeof(result));
    ok = frame.host.query(frame.host.user, name, forward, &result, error, cap, check, cookie);
    if (ok != 1 || !check(cookie) || now != s->view.logical_ms ||
        memcmp(&frame.host, &s->weapon_classname, sizeof(frame.host)) ||
        memcmp(name, expected, sizeof(name)) || memcmp(input, expected, sizeof(expected))) return 0;
    *out = result;
    return 1;
}
