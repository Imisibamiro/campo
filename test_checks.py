import copy,json,unittest
from update import problems
L=json.load(open('cameras-uk.json'))
class T(unittest.TestCase):
    def bad(s,f):
        n=copy.deepcopy(L);f(n);return problems(n,L)
    def test_good(s):s.assertEqual(problems(L,L),[])
    def test_vanished(s):s.assertTrue(s.bad(lambda n:n.update(cameras=[c for i,c in enumerate(n['cameras']) if i%8])))
    def test_zones_gone(s):s.assertTrue(s.bad(lambda n:n.update(zones=n['zones'][:40])))
    def test_abroad(s):s.assertTrue(s.bad(lambda n:n['cameras'][0].update(lon=9)))
    def test_limit(s):s.assertTrue(s.bad(lambda n:n['cameras'][0].update(limit=300)))
    def test_repeat(s):s.assertTrue(s.bad(lambda n:n['cameras'][0].update(id=n['cameras'][1]['id'])))
unittest.main()
