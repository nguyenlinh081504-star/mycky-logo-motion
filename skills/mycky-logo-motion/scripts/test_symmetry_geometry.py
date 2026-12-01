import math,unittest
from symmetry_geometry import rotate,mirror_y,fit_half_turn,fit_mirror_axis,axis_from_gap,parent_and_clone,smootherstep

class SymmetryGeometryTests(unittest.TestCase):
 def test_clockwise_screen_quarter_turn_and_rigid_distances(self):
  self.assertAlmostEqual(rotate((12,20),(10,20),.5)[0],10)
  self.assertAlmostEqual(rotate((12,20),(10,20),.5)[1],22)
  for q in [0,.1,.5,.9,1]:
   a=rotate((12,20),(10,20),q);b=rotate((10,23),(10,20),q)
   self.assertAlmostEqual(math.dist(a,b),math.sqrt(13))
 def test_halfturn_and_mirror_keep_different_vertical_roles(self):
  self.assertEqual(tuple(round(x,8) for x in rotate((13,17),(10,20),1)),(7,23))
  self.assertEqual(tuple(round(x,8) for x in mirror_y((13,17),10,1)),(7,17))
  self.assertAlmostEqual(mirror_y((13,17),10,.5)[0],10)
  self.assertEqual(mirror_y((13,17),10,.5)[1],17)
 def test_halfturn_endpoint_does_not_determine_direction(self):
  for p in [(2,3),(4,-1)]:
   self.assertLess(math.dist(rotate(p,(0,0),1),rotate(p,(0,0),1,angle=-math.pi)),1e-10)
  self.assertGreater(math.dist(rotate((2,3),(0,0),.5),rotate((2,3),(0,0),.5,angle=-math.pi)),7)
 def test_multiple_pairs_find_pivot_and_reject_one_bad_landmark(self):
  a=[(2,3),(4,9),(8,1)];b=[(18,37),(16,31),(12,39)]
  good=fit_half_turn(a,b,.01);self.assertEqual(good['pivot'],(10,20));self.assertTrue(good['landmarks_fit'])
  self.assertFalse(fit_half_turn(a,b[:-1]+[(12,42)],.1)['landmarks_fit'])
  with self.assertRaises(ValueError):fit_half_turn(a[:1],b[:1],1)
 def test_mirror_fit_requires_preserved_y_and_enough_pairs(self):
  a=[(2,3),(4,9),(8,1)];b=[(18,3),(16,9),(12,1)]
  self.assertEqual(fit_mirror_axis(a,b,.01)['axis'],10)
  self.assertTrue(fit_mirror_axis(a,b,.01)['landmarks_fit'])
  self.assertFalse(fit_mirror_axis(a,[(18,37),(16,31),(12,39)],.1)['landmarks_fit'])
  with self.assertRaises(ValueError):fit_mirror_axis(a[:1],b[:1],1)
 def test_gap_sign_depends_on_clone_side(self):
  self.assertEqual(axis_from_gap(366,12,'left'),360)
  self.assertEqual(axis_from_gap(354,12,'right'),360)
  self.assertEqual(mirror_y((366,400),360,1),(354,400))
  self.assertEqual(axis_from_gap(360,0,'left'),360)
  with self.assertRaises(ValueError):axis_from_gap(360,-1,'left')
 def test_parent_centering_and_pre_rotated_birth_share_pose(self):
  prepared=rotate((2,0),(0,0),1,angle=math.pi/6)
  parent,child=parent_and_clone(prepared,(0,0),0,(-4,8));self.assertEqual(parent,child)
  end_parent,end_child=parent_and_clone(prepared,(0,0),1,(-4,8))
  self.assertAlmostEqual(end_parent[0]-prepared[0],-4)
  self.assertAlmostEqual(end_parent[1]-prepared[1],8)
  self.assertAlmostEqual((end_parent[0]+end_child[0])/2,-4)
  self.assertAlmostEqual((end_parent[1]+end_child[1])/2,8)
 def test_monotone_progress_no_overshoot_and_reject_invalid_values(self):
  s=[smootherstep(i/100) for i in range(101)];self.assertEqual(s[0],0);self.assertEqual(s[-1],1)
  self.assertTrue(all(0<=x<=1 for x in s));self.assertTrue(all(a<=b for a,b in zip(s,s[1:])))
  for q in [-.1,1.1,float('nan')]:
   with self.assertRaises(ValueError):smootherstep(q)

if __name__=='__main__':unittest.main()
