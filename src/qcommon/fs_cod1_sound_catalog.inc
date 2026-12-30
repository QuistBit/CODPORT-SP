/* A short, synchronous read of the sound directory as mounted by files.c.
 * Independent calls and the first request of every native execution prove
 * the complete packed image. Neither server time nor map ID is a read scope.
 * Only plain PK3 members whose complete representation can be proved are
 * admitted. All other cases return 0 to use the ordinary filesystem calls. */
#include "cod1_sound_catalog.h"
#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <sys/stat.h>

#define C1SA_PACKED (256u * 1024u)
#define C1SA_SPAN (64u * 1024u)
#define C1SA_PATHS 128
typedef struct {
    pack_t *pak;
    unzFile mounted;
    unsigned long directory, local, length, offset;
    unz_file_info info;
} fsAliasMember_t;

typedef struct {
    unsigned generation, count, used, paths, reused, waveHits;
    /* Only positive observations from this particular call. A collision
     * forces another real directory lookup. No PCM or file handle is held. */
    struct { pack_t *pak; unzFile mounted; unsigned long directory; } waves[C1SA_WAVS];
    uint64_t invocation;
    searchpath_t *roots[C1SA_PATHS];
    fsAliasMember_t entries[C1SA_MEMBERS];
    unsigned char packed[C1SA_PACKED];
    unsigned char work[C1SA_SPAN];
} fsAliasProof_t;

static fsAliasProof_t *fsAliasProof;
static unsigned fsAliasSerial;

static void FS_FreeAliasCatalog(void) {
    free(fsAliasProof);
    fsAliasProof = NULL;
}

void FS_Cod1AliasInvalidateView(void) {
    if (fsAliasProof) fsAliasProof->invocation = 0;
}

static int FS_AliasNamespace(const char *branch, fsAliasProof_t *capture) {
    searchpath_t *s;
    unsigned paths = 0;
    int i;
    if (!fs_searchpaths || !fs_debug || fs_debug->integer ||
        !fs_copyfiles || fs_copyfiles->integer ||
        !fs_restrict || fs_restrict->integer || fs_numServerPaks) return 0;
    for (i = 1; i < MAX_FILE_HANDLES; ++i)
        if (!fsh[i].handleFiles.file.o) break;
    if (i == MAX_FILE_HANDLES) return 0;
    for (s = fs_searchpaths; s; s = s->next) {
        if (paths == C1SA_PATHS) return 0;
        if (capture) {
            if (capture->generation) {
                if (paths >= capture->paths || capture->roots[paths] != s) return 0;
            } else capture->roots[paths] = s;
        }
        ++paths;
        if (s->pack) {
            if (s->dir) return 0;
        } else if (s->dir) {
            const directory_t *d = s->dir;
            const char *path;
            if (strlen(d->path) + strlen(d->gamedir) + strlen(branch) + 4 >= MAX_OSPATH)
                return 0;
            path = FS_BuildOSPath(d->path, d->gamedir, branch);
            if (!path || !*path) return 0;
#ifdef _WIN32
            { struct _stat st;
              unsigned long error = 0;
              if (_stat(path, &st) == 0 || errno != ENOENT ||
                  _get_doserrno(&error) || (error != 2 && error != 3)) return 0; }
#else
            { struct stat st;
              if (stat(path, &st) == 0 || errno != ENOENT) return 0; }
#endif
        } else return 0;
    }
    if (capture) {
        if (capture->generation) return capture->paths == paths;
        capture->paths = paths;
    }
    return 1;
}

static pack_t *FS_AliasOwner(const char *path, unsigned long *pos) {
    unsigned h = FS_HashFileNameRaw(path);
    searchpath_t *s;
    if (strstr(path, "levelshots") || strstr(path, "qagame.qvm") ||
        strstr(path, "cgame.qvm") || strstr(path, "ui.qvm")) return NULL;
    for (s = fs_searchpaths; s; s = s->next) {
        pack_t *pak = s->pack;
        fileInPack_t *entry;
        if (!pak || !FS_PakIsPure(pak)) continue;
        for (entry = pak->hashTable[h & (pak->hashSize - 1)]; entry; entry = entry->next) {
            if (FS_FilenameCompare(entry->name, path)) continue;
            *pos = entry->pos;
            return pak;
        }
    }
    return NULL;
}

static unsigned FS_Alias16(const unsigned char *p) {
    return p[0] | ((unsigned)p[1] << 8);
}

static unsigned FS_Alias32(const unsigned char *p) {
    return FS_Alias16(p) | (FS_Alias16(p + 2) << 16);
}

/* Admission copies the exact input delivered to the real inflater, including
 * replay from unzReadSoundAliasTable. A different record cannot enter by
 * matching only its directory data. Unsupported encodings take the old path. */
static int FS_AliasCapture(const char *path, fsAliasProof_t *p, fsAliasMember_t *m,
                           fileHandle_t f, unsigned size) {
    unz_s *z;
    file_in_zip_read_info_s *r;
    unsigned char *b;
    unsigned n = (unsigned)strlen(path), head = 30 + n;
    if (!fsh[f].zipFile || !fsh[f].handleFiles.unique ||
        fsh[f].zipFilePos != m->directory) return 0;
    z = (unz_s *)fsh[f].handleFiles.file.z;
    if (!z || !z->current_file_ok || z->pos_in_central_dir != m->directory ||
        z->byte_before_the_zipfile || !z->pfile_in_zip_read) return 0;
    m->info = z->cur_file_info;
    m->local = z->cur_file_info_internal.offset_curfile;
    r = z->pfile_in_zip_read;
    if (m->info.compression_method != 8 || m->info.flag & ~6u ||
        m->info.uncompressed_size != size || m->info.size_filename != n ||
        !m->info.compressed_size || m->info.compressed_size > C1SA_SPAN - head ||
        m->local > LONG_MAX - C1SA_SPAN || r->size_local_extrafield ||
        r->rest_read_compressed || r->rest_read_uncompressed || !r->read_buffer ||
        !r->stream.next_in || r->stream.avail_in > m->info.compressed_size ||
        (uintptr_t)r->stream.next_in - (uintptr_t)r->read_buffer !=
            m->info.compressed_size - r->stream.avail_in ||
        r->pos_in_zipfile != m->local + head + m->info.compressed_size) return 0;
    m->length = head + m->info.compressed_size;
    if (m->length > C1SA_PACKED - p->used) return 0;
    m->offset = p->used;
    b = p->packed + p->used;
    if (fseek(z->file, (long)m->local, SEEK_SET) || fread(b, 1, head, z->file) != head ||
        FS_Alias32(b) != 0x04034b50u || FS_Alias16(b + 6) != m->info.flag ||
        FS_Alias16(b + 8) != 8 || FS_Alias32(b + 14) != m->info.crc ||
        FS_Alias32(b + 18) != m->info.compressed_size ||
        FS_Alias32(b + 22) != size || FS_Alias16(b + 26) != n ||
        FS_Alias16(b + 28) || memcmp(b + 30, path, n)) return 0;
    memcpy(b + head, r->read_buffer, m->info.compressed_size);
    p->used += m->length;
    return 1;
}

static int FS_AliasCold(fsAliasProof_t *p, cod1AliasCatalog_t *out) {
    char names[32768] = {0};
    unsigned at = 0;
    int i, count;
    if (fsAliasSerial == UINT_MAX) return 0;
    count = FS_GetFileList("soundaliases", ".csv", names, sizeof(names));
    if (count < 1 || count > C1SA_MEMBERS) return 0;
    out->used = 0;
    for (i = 0; i < count; ++i) {
        fsAliasMember_t *m = &p->entries[i];
        cod1AliasTable_t *csv = &out->csv[i];
        const char *name = names + at;
        fileHandle_t f = 0;
        int n, ok = 0;
        at += (unsigned)strlen(name) + 1;
        if (at >= sizeof(names) || strlen(name) + 13 >= sizeof(csv->path)) return 0;
        strcpy(csv->path, "soundaliases/");
        strcat(csv->path, name);
        if (!FS_IsSoundAliasTable(csv->path) || strstr(csv->path, "..") ||
            *name == '.' || name[strspn(name, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.")] ||
            strstr(csv->path, "rtcwkey")) return 0;
        m->pak = FS_AliasOwner(csv->path, &m->directory);
        if (!m->pak || m->pak->sharedZipInUse) return 0;
        m->mounted = m->pak->handle;
        /* Avoid escalating an unavailable, possibly unused member into a
         * fatal unique reopen here. The ordinary parser may exit earlier. */
        {
            FILE *preflight = fopen(m->pak->pakFilename, "rb");
            if (!preflight || fclose(preflight)) return 0;
        }
        n = FS_FOpenFileRead(csv->path, &f, qtrue);
        if (!f) return 0;
        if (n > 0 && (unsigned)n <= C1SA_BUDGET - out->used && fsh[f].zipFile) {
            fsh[f].fileSize = n;
            if (FS_Read(out->decoded + out->used, n, f) == n)
                ok = FS_AliasCapture(csv->path, p, m, f, (unsigned)n);
        }
        FS_FCloseFile(f);
        if (!ok) return 0;
        csv->offset = out->used;
        csv->size = (unsigned)n;
        out->used += (unsigned)n;
    }
    out->count = p->count = (unsigned)count;
    return 1;
}

/* A unique FS_FOpenFileRead opens the current file, but usually obtains
 * the directory record from the mount. Require agreement with both. No
 * member stream is borrowed, repositioned or closed by this helper. */
static int FS_AliasDirectory(pack_t *pak, unz_s *fresh, unsigned long pos) {
    unz_s *mounted = (unz_s *)pak->handle;
    if (pak->sharedZipInUse || mounted->pfile_in_zip_read) return 0;
    unzSetCurrentFileInfoPosition((unzFile)fresh, pos);
    unzSetCurrentFileInfoPosition(pak->handle, pos);
    return fresh->current_file_ok && mounted->current_file_ok &&
           fresh->cur_file_info_internal.offset_curfile ==
               mounted->cur_file_info_internal.offset_curfile &&
           !memcmp(&fresh->cur_file_info, &mounted->cur_file_info, sizeof(unz_file_info));
}

/* Rows preserve FS_GetFileList order. Coalesce only file reads, and include
 * the complete local header of every member in the byte comparison. */
static int FS_AliasProofRead(fsAliasProof_t *p) {
    unsigned i = 0, k;
    while (i < p->count) {
        fsAliasMember_t *first = &p->entries[i];
        pack_t *pak = first->pak;
        unz_s z = *(unz_s *)pak->handle;
        int ok = 1;
        if (pak->sharedZipInUse || z.pfile_in_zip_read) return 0;
        z.file = fopen(pak->pakFilename, "rb");
        if (!z.file) return 0;
        while (i < p->count && p->entries[i].pak == pak && ok) {
            unsigned last = i;
            unsigned long start = p->entries[i].local, end = start;
            while (last < p->count) {
                fsAliasMember_t *m = &p->entries[last];
                if (m->pak != pak || m->local < end ||
                    m->local + m->length - start > C1SA_SPAN) break;
                if (!FS_AliasDirectory(pak, &z, m->directory) ||
                    z.cur_file_info_internal.offset_curfile != m->local ||
                    memcmp(&z.cur_file_info, &m->info, sizeof(m->info))) {
                    ok = 0;
                    break;
                }
                end = m->local + m->length;
                ++last;
            }
            if (!ok || last == i || fseek(z.file, (long)start, SEEK_SET) ||
                fread(p->work, 1, end - start, z.file) != end - start) {
                ok = 0;
                break;
            }
            for (k = i; k < last; ++k) {
                fsAliasMember_t *m = &p->entries[k];
                if (memcmp(p->packed + m->offset, p->work + (m->local - start), m->length)) {
                    ok = 0;
                    break;
                }
            }
            i = last;
        }
        if (fclose(z.file) || !ok) return 0;
    }
    return 1;
}

/* The packed image belongs to this mount. Check the actual owner and
 * position before dereferencing any saved archive, even for a repeated
 * request. Never touch another borrower's cursor. The decoded image is
 * private to GAME, populated only on a successful cold read. */
static int FS_AliasMounted(const fsAliasProof_t *p, const cod1AliasCatalog_t *out) {
    unsigned i, used = 0;
    if (out->count != p->count) return 0;
    for (i = 0; i < p->count; ++i) {
        const fsAliasMember_t *m = &p->entries[i];
        const cod1AliasTable_t *csv = &out->csv[i];
        unsigned n = m->info.size_filename;
        unsigned long pos;
        pack_t *pak;
        if (n >= sizeof(csv->path) || csv->path[n] ||
            memcmp(csv->path, p->packed + m->offset + 30, n) ||
            csv->offset != used || csv->size != m->info.uncompressed_size) return 0;
        used += csv->size;
        pak = FS_AliasOwner(csv->path, &pos);
        if (!pak || pak != m->pak || pos != m->directory || pak->sharedZipInUse ||
            !pak->handle || pak->handle != m->mounted ||
            ((unz_s *)pak->handle)->pfile_in_zip_read) return 0;
    }
    return out->used == used;
}

static int FS_AliasLoad(cod1AliasCatalog_t *out, uint64_t invocation) {
    fsAliasProof_t *p;
    unsigned i;
    if (!fsAliasProof && !FS_AliasNamespace("soundaliases", NULL)) return 0;
    if (!fsAliasProof) fsAliasProof = calloc(1, sizeof(*fsAliasProof));
    p = fsAliasProof;
    if (!p || !FS_AliasNamespace("soundaliases", p)) return 0;
    p->reused = 0;
    if (invocation && (invocation != p->invocation || out->generation != p->generation))
        memset(p->waves, 0, sizeof(p->waves));
    if (p->generation && out->generation == p->generation) {
        if (!FS_AliasMounted(p, out)) return 0;
        /* One immutable CSV view per actual synchronous native call.
         * Loose directories and ownership are still checked per request.
         * External PK3 edits enter at the next invocation or direct read. */
        if (invocation && invocation == p->invocation) p->reused = p->used;
        else if (!FS_AliasProofRead(p)) return 0;
        p->invocation = invocation;
        for (i = 0; i < p->count; ++i) p->entries[i].pak->referenced |= FS_GENERAL_REF;
        return 1;
    }
    p->invocation = 0;
    p->used = p->generation = 0;
    if (!FS_AliasCold(p, out) || !FS_AliasProofRead(p)) return 0;
    p->generation = out->generation = ++fsAliasSerial;
    p->invocation = invocation;
    return 1;
}

int FS_Cod1AliasTables(cod1AliasCatalog_t *out, int bytes) {
    return FS_Cod1AliasTablesForCall(out, bytes, 0);
}

int FS_Cod1AliasTablesForCall(cod1AliasCatalog_t *out, int bytes, uint64_t invocation) {
    int saved = errno, ok;
    if (!out || bytes != sizeof(*out)) {
        FS_Cod1AliasInvalidateView();
        return 0;
    }
    ok = FS_AliasLoad(out, invocation);
    if (!ok) {
        FS_FreeAliasCatalog();
        out->generation = 0;
    }
    errno = saved;
    return ok;
}

/* A positive .wav probe observes the signed directory size. It does not
 * consume samples, select a variant or change a playback cursor. Only
 * successful complete batches use this path; uncertain rows fall back. */
static int FS_AliasBatch(const cod1AliasWaves_t *w, fsAliasProof_t *view) {
    pack_t *seen[C1SA_WAVS], *previous = NULL;
    unz_s z;
    unsigned i;
    int ok = 0;
    if (!w->count || w->count > C1SA_WAVS || !FS_AliasNamespace("sound", view)) return 0;
    for (i = 0; i < w->count; ++i) {
        const char *path = w->path[i];
        unsigned long pos;
        size_t n;
        unsigned bucket;
        pack_t *pak;
        if (!memchr(path, 0, C1SA_PATH)) goto done;
        n = strlen(path);
        if (n <= 10 || strncmp(path, "sound/", 6) || Q_stricmp(path + n - 4, ".wav") ||
            strstr(path, "..") || strchr(path, ':') || strstr(path, "rtcwkey")) goto done;
        pak = FS_AliasOwner(path, &pos);
        if (!pak || !pak->handle || pak->sharedZipInUse ||
            ((unz_s *)pak->handle)->pfile_in_zip_read) goto done;
        bucket = (unsigned)(pos ^ (pos >> 7)) % C1SA_WAVS;
        if (view && view->waves[bucket].pak == pak &&
            view->waves[bucket].mounted == pak->handle &&
            view->waves[bucket].directory == pos) {
            ++view->waveHits;
            seen[i] = pak;
            continue;
        }
        if (pak != previous) {
            if (previous) {
                previous = NULL;
                if (fclose(z.file)) return 0;
            }
            z = *(unz_s *)pak->handle;
            if (z.pfile_in_zip_read) return 0;
            z.file = fopen(pak->pakFilename, "rb");
            if (!z.file) return 0;
            previous = pak;
        }
        if (!FS_AliasDirectory(pak, &z, pos) || (int)z.cur_file_info.uncompressed_size <= 0 ||
            !z.cur_file_info.compressed_size ||
            (z.cur_file_info.compression_method != 0 && z.cur_file_info.compression_method != 8)) goto done;
        if (view) {
            view->waves[bucket].pak = pak;
            view->waves[bucket].mounted = pak->handle;
            view->waves[bucket].directory = pos;
        }
        seen[i] = pak;
    }
    ok = 1;
done:
    if (previous && fclose(z.file)) return 0;
    if (ok) for (i = 0; i < w->count; ++i) seen[i]->referenced |= FS_GENERAL_REF;
    return ok;
}

int FS_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes) {
    return FS_Cod1AliasWavesForCall(in, bytes, 0);
}

int FS_Cod1AliasWavesForCall(const cod1AliasWaves_t *in, int bytes, uint64_t invocation) {
    int saved = errno, ok;
    fsAliasProof_t *view = fsAliasProof;
    /* A wave batch can join a current CSV read. It never establishes one. */
    if (!invocation || !view || view->invocation != invocation) view = NULL;
    if (view) view->waveHits = 0;
    ok = in && bytes == sizeof(*in) && FS_AliasBatch(in, view);
    if (!ok || !view) FS_Cod1AliasInvalidateView();
    errno = saved;
    return ok;
}
