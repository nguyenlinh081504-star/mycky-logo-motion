import math,unittest
from symmetry_geometry import radial_point,sequential_phase,binary_phase,orbit_metrics

class RadialGeometryTests(unittest.TestCase):
 def rounded_set(self,points):return {tuple(round(x,8) for x in p) for p in points}
 def test_regular_k3_k4_k8_preserve_radius_and_unique_angles(self):
  for k in [3,4,8]:
   pts=[radial_point((12,20),(10,20),k,i) for i in range(k)]
   self.assertEqual(len(self.rounded_set(pts)),k)
   for p in pts:self.assertAlmostEqual(math.dist(p,(10,20)),2)
   self.assertAlmostEqual(math.dist(pts[0],pts[1]),4*math.sin(math.pi/k))
 def test_chained_birth_is_previous_stopped_parent_not_original(self):
  a=sequential_phase((12,20),(10,20),4,2,0)
  self.assertEqual(a['parent_index'],1);self.assertLess(math.dist(a['moving'],a['static'][1]),1e-12)
  self.assertGreater(math.dist(a['moving'],a['static'][0]),2)
  end=sequential_phase((12,20),(10,20),4,2,1)
  self.assertLess(math.dist(end['moving'],(8,20)),1e-10)
 def test_chained_static_set_does_not_move_through_phase(self):
  a=sequential_phase((5,8),(1,2),3,2,0)
  for q in [.1,.5,.9,1]:self.assertEqual(sequential_phase((5,8),(1,2),3,2,q)['static'],a['static'])
 def test_binary_generations_duplicate_entire_existing_cohort(self):
  for stage,n in enumerate([1,2,4]):
   birth=binary_phase((12,20),(10,20),stage,0);end=binary_phase((12,20),(10,20),stage,1)
   self.assertEqual(len(birth['static']),n);self.assertEqual(len(birth['moving']),n)
   for p,r in zip(birth['static'],birth['moving']):self.assertLess(math.dist(p,r),1e-12)
   self.assertEqual(len(self.rounded_set(end['static']+end['moving'])),2*n)
   self.assertEqual(self.rounded_set(end['static']+end['moving']),self.rounded_set(radial_point((12,20),(10,20),2*n,i) for i in range(2*n)))
 def test_binary_halfway_has_four_simultaneous_children_in_last_stage(self):
  mid=binary_phase((12,20),(10,20),2,.5);self.assertEqual(len(mid['moving']),4)
  for a,b in zip(mid['static'],mid['moving']):self.assertAlmostEqual(math.dist(a,b),4*math.sin(math.pi/16))
 def test_ratio_requires_declared_extent_and_anchor(self):
  m=orbit_metrics((3,4),(0,0),20,10);self.assertEqual(m['radius'],5)
  self.assertEqual(m['R_over_D_box'],.25);self.assertEqual(m['R_over_D_circle'],.5)
 def test_invalid_degree_stage_or_extent_is_rejected(self):
  for k in [0,1,2.5]:
   with self.assertRaises(ValueError):radial_point((1,0),(0,0),k,0)
  with self.assertRaises(ValueError):sequential_phase((1,0),(0,0),4,4,.5)
  with self.assertRaises(ValueError):binary_phase((1,0),(0,0),-1,.5)
  with self.assertRaises(ValueError):orbit_metrics((1,0),(0,0),0)

if __name__=='__main__':unittest.main()
