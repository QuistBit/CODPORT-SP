"""The optional campaign sample can only observe a closed GAME tick."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import instrument as I
import campaign_input
import route_population as live

ACTUAL = ("campaign_population campaign_live campaign_wire campaign_enemies "
          "campaign_actor_mask campaign_live_mask campaign_owners campaign_logic "
          "campaign_pose campaign_player").split()


class CampaignObservation(unittest.TestCase):
    def test_overlay(self):
        changes,sites,pins=I.staging(I.ROOT,I.load(I.HERE/'points'))
        campaign_input.stage(I.ROOT,changes,pins,I.active,I.once)
        orig=changes.copy()
        n=len(sites.rows)
        live.stage(changes,sites,I.once,I.definition)
        self.assertEqual([x[1] for x in sites.rows[n:]],['CampaignLiveSample',*ACTUAL])
        gm,host='game/g_main.c','game/gsc_host/g_cod1_entity_host.c'
        self.assertEqual([k for k in sorted(changes) if changes[k]!=orig[k]],sorted([gm,host]))
        text=changes[gm].decode('utf8')
        start,end=I.definition(text,'G_RunFrameSliceImpl')[-2:]
        body=text[start:end]
        self.assertEqual(body.count('C1Perf_MapPopulation();'),1)
        self.assertIn('g_frameSliceStage = G_FRAME_CLOSED;'+live.CALL+'    if (g_actorBenchmarkActive',body)
        text=changes[host].decode('utf8')
        start,end=I.definition(text,'C1Perf_MapPopulation')[-2:]
        sample=text[start:end]
        self.assertEqual(sample.count('C1Perf_Work('),len(ACTUAL))
        self.assertEqual(sample.count('C1Perf_Begin('),1)
        self.assertEqual(sample.count('C1Perf_End('),1)
        self.assertEqual(sample.count('population++;'),1)
        self.assertEqual(sample.count('live++;'),1)
        self.assertIn('s->serial!=a->serial||!ActorRefEqual(&s->owner,&a->owner)',sample)
        self.assertIn('a->alive&&a->nativeDataInitialized&&a->spatial.linked',sample)
        for k in ('G_Printf','trap_','C1AB_Follow','C1PERF_','@','G_Cod1','malloc','calloc','free('):
            self.assertNotIn(k,sample)
        bogus=orig.copy()
        bogus[host]=bogus[host].replace(b'a->spatial.linked)live++;',b'0)live++;')
        with self.assertRaisesRegex(ValueError,'live mask'):
            live.stage(bogus,sites,I.once,I.definition)
        self.assertEqual(live.stage.__module__,'route_population')


    def test_incomplete_overlay(self):
        for main,host in [(b"",b""),(b"static unsigned g_profileMapSeed;",b"")]:
            changes={'game/g_main.c':main,'game/gsc_host/g_cod1_entity_host.c':host}
            original=changes.copy()
            with self.assertRaisesRegex(ValueError,'campaign profiling overlay'):
                live.stage(changes,None,I.once,I.definition)
            self.assertEqual(changes,original)

    def test_versioned_source(self):
        import hashlib
        changes,sites,pins=I.staging(I.ROOT,I.load(I.HERE/'points'))
        campaign_input.stage(I.ROOT,changes,pins,I.active,I.once)
        meta=live.stage(changes,sites,I.once,I.definition)
        self.assertEqual(meta,{'version':1,'sha256':hashlib.sha256(
            Path(live.__file__).read_bytes()).hexdigest()})


if __name__=='__main__':
    unittest.main()
