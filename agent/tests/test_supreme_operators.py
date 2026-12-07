"""Numeric endpoint and failure tests for V6 operator kernels."""
import unittest
import numpy as np
import cv2
from agent import supreme_operators as o

class SupremeOperatorTests(unittest.TestCase):
    def setUp(self):
        self.mask=np.zeros((64,64),np.float32);self.mask[12:52,20:44]=1
        self.rgba=np.zeros((64,64,4),np.uint8);self.rgba[:,:,3]=(self.mask*255).astype(np.uint8)
    def test_registry_has_eleven_kernels_for_ten_lessons(self):
        self.assertEqual(len(o.OPERATORS),11)
        for fn in o.OPERATORS.values(): self.assertTrue(callable(fn))
    def test_trim_prefix_halo_and_endpoints(self):
        m=np.zeros((40,80),np.float32);m[16:24,10:71]=1
        halo=np.zeros_like(m);halo[:,38:42]=1
        path=[[10,20],[70,20]]
        self.assertEqual(o.trim_path_interlock(m,path,0,halo).sum(),0)
        end=o.trim_path_interlock(m,path,1,halo)
        np.testing.assert_array_equal(end,m*(1-halo))
        mid=o.trim_path_interlock(m,path,.5,halo)
        self.assertEqual(mid[:,45:].sum(),0)
        self.assertGreater(mid[:,:35].sum(),0)
    def test_trim_crossing_requires_ownership(self):
        with self.assertRaises(ValueError):
            o.trim_path_interlock(self.mask,[[4,4],[60,60],[4,60],[60,4]],.5)
    def test_wordmark_rest_and_no_gray_box(self):
        result=o.wordmark_split_blur_snap([self.rgba],1,offsets=[(-20,0)])
        np.testing.assert_array_equal(result,self.rgba)
        moved=o.wordmark_split_blur_snap([self.rgba],.3,offsets=[(-20,0)])
        self.assertTrue(np.all(moved[:,:,:3]==0))
        white=o.composite_over(moved,np.full_like(moved,255))
        self.assertTrue(np.all(white[0,:]==255))
    def test_sdf_morph_endpoints_counters_and_slit(self):
        target=self.mask.copy();target[:18,10:54]=1
        np.testing.assert_array_equal(o.sans_to_luxury_serif_sculpt(self.mask,target,0),self.mask)
        np.testing.assert_array_equal(o.sans_to_luxury_serif_sculpt(self.mask,target,1),target)
        c=np.zeros_like(target);c[24:40,26:38]=1
        mid=o.sans_to_luxury_serif_sculpt(self.mask*(1-c),target*(1-c),.5,counters=[(c,c)])
        self.assertEqual(mid[30,30],0)
        self.assertEqual(mid[0,0],0)
        self.assertEqual(mid[60,60],0)
        slit=np.zeros_like(target);slit[:,31:33]=1
        end=o.sans_to_luxury_serif_sculpt(self.mask,target,1,slit=slit)
        self.assertEqual(end[:,31:33].sum(),0)
    def test_carve_monotonic_and_does_not_paint_white(self):
        cutter=np.zeros_like(self.mask);cutter[:,30:35]=1
        a=o.subtractive_shard_carve(self.mask,.3,stem_mask=cutter,cutters=[(cutter,.3)])
        b=o.subtractive_shard_carve(self.mask,1,stem_mask=cutter,cutters=[(cutter,1)])
        self.assertTrue(np.all(b<=a))
        self.assertEqual(b[:,30:35].sum(),0)
        self.assertEqual(o.subtractive_shard_carve(self.mask,0,stem_mask=cutter).sum(),self.mask.sum())
    def test_arc_wedge_pinned_mapping(self):
        src=np.array([[5,5],[20,2],[35,5],[40,20],[35,35],[20,38],[5,35]],float)
        tgt=np.array([[5,5],[35,5],[40,12],[12,38],[6,35],[25,12]],float)
        result=o.arc_to_wedge_morph(src,tgt,.5,[0,3,6],[0,2,4],n=64)
        self.assertEqual(result.shape,(64,2))
        np.testing.assert_allclose(result[0],(src[0]+tgt[0])*.5)
        with self.assertRaises(ValueError):o.arc_to_wedge_morph(src,tgt,.5,[0,3,6],[0,2,4],stem_removed=False)
    def test_arc_wedge_rejects_winding_mismatch_and_keeps_polygon_corners(self):
        src=np.array([[5,5],[20,2],[35,5],[40,20],[35,35],[20,38],[5,35]],float)
        tgt=np.array([[5,5],[35,5],[40,12],[12,38],[6,35],[25,12]],float)
        end=o.arc_to_wedge_morph(src,tgt,1,[0,3,6],[0,2,4],n=64)
        for corner in tgt:
            self.assertLess(np.linalg.norm(end-corner,axis=1).min(),1e-8)
        with self.assertRaises(ValueError):
            o.arc_to_wedge_morph(src,tgt[::-1],.5,[0,3,6],[0,2,4])
    def test_magnetic_exact_end_and_direction(self):
        np.testing.assert_array_equal(o.shard_magnetic_lock(self.rgba,1,(-30,20)),self.rgba)
        a=o.shard_magnetic_lock(self.rgba,.5,(-30,20));b=o.shard_magnetic_lock(self.rgba,.5,(-30,20))
        np.testing.assert_array_equal(a,b)
        self.assertTrue(np.all(a[:,:,:3]==0))
    def test_radial_exact_rest_and_finite(self):
        np.testing.assert_array_equal(o.radial_whip_reveal(self.rgba,1),self.rgba)
        self.assertTrue(np.isfinite(o.radial_whip_reveal(self.rgba,.2)).all())
    def test_match_cut_keeps_logo_identical(self):
        a=np.full_like(self.rgba,255);b=a.copy();b[:,:,:3]=50
        x=o.dual_mockup_match_cut(a,b,self.rgba,0);y=o.dual_mockup_match_cut(a,b,self.rgba,1)
        np.testing.assert_array_equal(x[self.mask==1],y[self.mask==1])
        self.assertNotEqual(x[0,0,0],y[0,0,0])
    def test_counter_pulse_only_in_counter_and_rest(self):
        counter=np.zeros_like(self.mask);counter[25:40,26:38]=1
        art=self.rgba.copy();art[25:40,26:38,3]=0
        mid=o.negative_space_window_wipe(art,counter,.5)
        self.assertGreater(mid[30,30,0],0)
        np.testing.assert_array_equal(mid[counter==0],art[counter==0])
        np.testing.assert_array_equal(o.negative_space_window_wipe(art,counter,1),art)
    def test_weight_reduces_ink_without_corner_noise(self):
        a=o.stroke_weight_breathe(self.mask,0);b=o.stroke_weight_breathe(self.mask,1,end_radius=-3)
        np.testing.assert_array_equal(a,self.mask)
        self.assertLess(b.sum(),a.sum());self.assertTrue(np.all(b<=a))
    def test_pca_stagger_deterministic_and_rest(self):
        layers=[]
        for k in range(4):
            x=np.zeros_like(self.rgba);x[8+k*12:14+k*12,14:48,3]=255;layers.append(x)
        a=o.staggered_shard_assembly(layers,.5,distance=15)
        np.testing.assert_array_equal(a,o.staggered_shard_assembly(layers,.5,distance=15))
        end=o.staggered_shard_assembly(layers,1,distance=15)
        expected=layers[0]
        for layer in layers[1:]:expected=o.composite_over(layer,expected)
        np.testing.assert_array_equal(end,expected)
    def test_shard_stagger_hard_veto_precedes_35ms_lesson_suggestion(self):
        layers=[]
        for k in range(4):
            layer=np.zeros_like(self.rgba);layer[8+k*12:14+k*12,14:48,3]=255;layers.append(layer)
        for forbidden in [.035,.059,.121,.2]:
            with self.assertRaises(ValueError):
                o.staggered_shard_assembly(layers,.5,stagger_s=forbidden)
        for allowed in [.06,.08,.12]:
            self.assertEqual(o.staggered_shard_assembly(layers,.5,stagger_s=allowed).shape,self.rgba.shape)
    def test_invalid_inputs_fail_closed(self):
        for p in [-.1,1.1,float('nan')]:
            with self.assertRaises(ValueError):o.stroke_weight_breathe(self.mask,p)
        with self.assertRaises(ValueError):o.radial_whip_reveal(np.zeros((4,4,3),np.uint8),.5)
        with self.assertRaises(ValueError):o.sans_to_luxury_serif_sculpt(self.mask,np.zeros((2,2)),.5)
        with self.assertRaises(ValueError):o.staggered_shard_assembly([self.rgba]*4,.5,duration_s=.01)
if __name__=='__main__':unittest.main()
