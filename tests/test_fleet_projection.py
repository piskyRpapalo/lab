import copy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import unittest

from meta_harness.fleet_projection import Observation, project, FIELDS
from meta_harness.resource_admission import resources

NOW = datetime(2026, 11, 15, tzinfo=timezone.utc)
NODES = tuple(resources.sha({'fixture_node': i}) for i in range(6))
SOURCE = resources.sha('synthetic-source')


class FleetTests(unittest.TestCase):
    def obs(self, **changes):
        return replace(Observation(NODES[0], 'reachable', True, SOURCE,
                                   NOW.isoformat(), 'OBSERVED'), **changes)

    def run_projection(self, obs=(), **kw):
        return project(NODES, tuple(obs), now=kw.pop('now', NOW),
                       verify_source=kw.pop('verify_source', lambda _: True), **kw)

    def field(self, result, field='reachable'):
        return next(n for n in result['details'] if n['node_ref'] == NODES[0])['fields'][field]

    def bounds(self, result):
        self.assertEqual(result['summary']['authority'], 'none')
        self.assertFalse(result['summary']['dispatch_authorized'])
        self.assertFalse(result['summary']['physical_presence_verified'])
        self.assertLess(len(resources.encode(result['summary'])), 1024)
        for n in result['details']:
            self.assertEqual(n['admission']['state'], 'NO_DATA')

    def test_six_missing_nodes(self):
        r = self.run_projection()
        self.assertEqual(len(r['details']), 6)
        self.assertTrue(all(f['state'] == 'NO_DATA' for n in r['details'] for f in n['fields'].values()))
        self.bounds(r)

    def test_fresh_observed_and_declared(self):
        for basis in ('OBSERVED', 'DECLARED'):
            r = self.run_projection([self.obs(basis=basis)])
            self.assertEqual(self.field(r)['state'], basis)
            self.bounds(r)

    def test_expiry_boundary(self):
        for seconds, state in ((120, 'OBSERVED'), (121, 'STALE')):
            r = self.run_projection([self.obs(observed_at=(NOW-timedelta(seconds=seconds)).isoformat())])
            self.assertEqual(self.field(r)['state'], state)
            self.bounds(r)

    def test_future_invalid_naive_times(self):
        for time in ((NOW+timedelta(seconds=1)).isoformat(), 'bad', '2026-11-15T00:00:00'):
            r = self.run_projection([self.obs(observed_at=time)])
            self.assertEqual(self.field(r)['cause'], 'clock_invalid_or_future')
            self.bounds(r)

    def test_witness_required_and_fail_closed(self):
        def explode(_):
            raise RuntimeError('private-error')
        for witness in (None, lambda _: False, lambda _: 1, explode):
            r = self.run_projection([self.obs()], verify_source=witness)
            self.assertEqual(self.field(r)['state'], 'NO_DATA')
            self.assertNotIn('private-error', str(r))
            self.bounds(r)

    def test_duplicate_and_conflicting(self):
        for observations in ([self.obs(), self.obs()], [self.obs(), self.obs(value=False)]):
            r = self.run_projection(observations)
            self.assertEqual(self.field(r)['cause'], 'conflicting_observations')

    def test_unreachable_is_evidence_not_authority(self):
        r = self.run_projection([self.obs(value=False)])
        self.assertIs(self.field(r)['value'], False)
        self.bounds(r)

    def test_empty_catalog_not_inference_or_installation(self):
        r = self.run_projection([self.obs(field='catalog_models', value=[])])
        self.assertEqual(self.field(r, 'catalog_models')['value'], [])
        self.assertEqual(self.field(r, 'loaded_models')['state'], 'NO_DATA')
        self.bounds(r)

    def test_unknown_private_and_bad_values_rejected(self):
        for changes in ({'field':'private_path','value':'/private'}, {'node_ref':'x'},
                        {'source_ref':'x'}, {'basis':'MEASURED'}, {'field':'memory_total_bytes','value':True},
                        {'field':'memory_total_bytes','value':-1}, {'field':'os','value':'/private'},
                        {'field':'loaded_models','value':['model-name']}, {'value':1},
                        {'field':'loaded_models','value':[SOURCE,SOURCE]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.run_projection([self.obs(**changes)])

    def test_determinism_and_no_input_mutation(self):
        obs = [self.obs(), self.obs(field='loaded_models', value=[SOURCE, NODES[0]])]
        before = copy.deepcopy(obs)
        def witness(row):
            row['value'] = 'mutated'
            return True
        a = self.run_projection(obs, verify_source=witness)
        b = self.run_projection(list(reversed(obs)), verify_source=witness)
        self.assertEqual(a,b)
        self.assertEqual(before,obs)
        self.bounds(a)

    def test_memory_conflict(self):
        obs = [self.obs(field='memory_total_bytes', value=4), self.obs(field='memory_available_bytes', value=5)]
        self.assertEqual(self.field(self.run_projection(obs),'memory_available_bytes')['cause'],
                         'memory_observations_inconsistent')

    def test_input_bounds(self):
        for nodes in ((), NODES+(SOURCE,), (NODES[0],NODES[0]), ('private',)):
            with self.assertRaises(ValueError):
                project(nodes, (), now=NOW)
        with self.assertRaises(ValueError):
            self.run_projection([self.obs()]*257)
        with self.assertRaises(ValueError):
            self.run_projection(now=NOW.replace(tzinfo=None))

    def test_receipt_integrity(self):
        r = self.run_projection([self.obs()])
        s = r['summary']
        self.assertEqual(s['details_ref'], resources.sha(r['details']))
        self.assertEqual(s['receipt_ref'], resources.sha({k:v for k,v in s.items() if k!='receipt_ref'}))


class NativeMetricsBridgeTests(unittest.TestCase):
    field = FleetTests.field
    bounds = FleetTests.bounds

    def packet(self):
        return {'ok': True, 'scope': 'local_host_only', 'checked_at': int(NOW.timestamp()),
                'complete': True, 'metrics': {
                    'memory': {'estado': 'MEASURED', 'source': '/proc/meminfo',
                               'values': {'total_bytes': 10, 'available_bytes': 4,
                                          'swap_total_bytes': 2, 'swap_free_bytes': 1}},
                    'disk': {'estado': 'MEASURED', 'source': 'statvfs:/',
                             'values': {'total_bytes': 20, 'available_bytes': 8}}}}

    def bridge(self, packet, witness=lambda n, p: True, now=NOW):
        from meta_harness.fleet_projection import project_mcp_metrics
        return project_mcp_metrics(NODES, ((NODES[0], packet),), now=now, verify_sample=witness)

    def test_bridge_witness_and_no_admission(self):
        p = self.packet()
        before = copy.deepcopy(p)
        r = self.bridge(p)
        for field, value in (('memory_total_bytes', 10), ('memory_available_bytes', 4),
                             ('storage_available_bytes', 8)):
            self.assertEqual(self.field(r, field)['value'], value)
            self.assertEqual(self.field(r, field)['source_ref'], resources.sha(p))
        for field in ('reachable', 'catalog_models', 'loaded_models'):
            self.assertEqual(self.field(r, field)['state'], 'NO_DATA')
        self.bounds(r)
        self.assertEqual(p, before)

    def test_bridge_unwitnessed_or_stale(self):
        for witness in (None, lambda n,p: False, lambda n,p: 1):
            self.assertEqual(self.field(self.bridge(self.packet(), witness), 'memory_total_bytes')['state'], 'NO_DATA')
        r = self.bridge(self.packet(), now=NOW+timedelta(seconds=121))
        self.assertEqual(self.field(r, 'memory_total_bytes')['state'], 'STALE')
        self.bounds(r)

    def test_bridge_remote_is_not_reachability(self):
        p = self.packet() | {'scope': 'owner_pinned_ssh_read', 'alias': 'fixture',
                             'received_at': int(NOW.timestamp()), 'boot_ref': SOURCE, 'witness_ref': NODES[1]}
        r = self.bridge(p, lambda n,v: n == NODES[0] and v == p)
        self.assertEqual(self.field(r, 'memory_total_bytes')['state'], 'OBSERVED')
        self.assertEqual(self.field(r, 'reachable')['state'], 'NO_DATA')
        p['witness_ref'] = 'bad'
        with self.assertRaises(ValueError):
            self.bridge(p)

    def test_bridge_invalid_rows_never_zero(self):
        p = self.packet()
        p['metrics']['memory']['values']['available_bytes'] = 11
        p['metrics']['disk']['source'] = '/private'
        r = self.bridge(p)
        self.assertEqual(self.field(r, 'memory_available_bytes')['state'], 'NO_DATA')
        self.assertEqual(self.field(r, 'storage_available_bytes')['state'], 'NO_DATA')
        self.assertNotIn('/private', str(r))
        self.bounds(r)

    def test_bridge_rejected_sample(self):
        r = self.bridge({'estado': 'NO_DATA', 'causa': 'owner_telemetry_grant_missing_or_expired'})
        self.assertEqual(self.field(r, 'memory_total_bytes')['state'], 'NO_DATA')
        self.bounds(r)


if __name__ == '__main__':
    unittest.main()
