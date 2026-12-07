"""Measured gates: positive, negative and missing-evidence paths."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
import numpy as np
from agent.supreme_auditor import audit_motion_continuity, frame_evidence_digest, audited_export
from agent.common import get_lab

WORK=Path(os.environ.get('MYCKY_TEST_SCRATCH') or get_lab().CONFIG.get('scratch_root') or Path.cwd())/'auditor-tests'
WORK.mkdir(parents=True,exist_ok=True)

class AuditorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rgb=np.full((1920,1080,3),255,np.uint8)
        cls.rgb[840:870,525:555]=0
        cls.mask=np.zeros((1920,1080),bool);cls.mask[840:870,525:555]=True
    def args(self, frames=None):
        frames=frames or [self.rgb]*45
        d=dict(frames=frames,target_logo_mask=self.mask,timestamps=np.arange(len(frames))/60,
               background_masks=[~self.mask]*len(frames),icon_masks=[self.mask]*len(frames),
               scene_types=['white']*len(frames),selection_rationale={'schema':'SelectionRationale','selected':['L25']},
               source_hash='abc123',output_dir=Path(tempfile.mkdtemp(dir=WORK)))
        digest=frame_evidence_digest(frames,self.mask,'abc123')
        d['visual_review']={'reviewer':'test-reviewer','frame_digest':digest,'passed':True}
        return d
    def test_all_six_pass_and_real_16frame_sheet(self):
        r=audit_motion_continuity(**self.args())
        self.assertTrue(r['passed'],r)
        self.assertEqual(set(r['gates']),{'G1','G2','G3','G4','G5','G6'})
        from PIL import Image
        self.assertTrue(Path(r['sheet']).is_file())
        self.assertEqual(len(r['sheet_frame_indices']),16)
        with Image.open(r['sheet']) as im:self.assertGreater(im.size[0],0)
    def test_jump_fails_g1(self):
        moved=self.rgb.copy();moved[:]=255;moved[840:870,725:755]=0
        fs=[self.rgb]*44+[moved]
        r=audit_motion_continuity(**self.args(fs))
        self.assertEqual(r['gates']['G1']['status'],'FAIL')
    def test_blank_flash_one_and_two_frames_fail_g2(self):
        for length in [1,2]:
            fs=[self.rgb]*45
            for i in range(15,15+length):fs[i]=np.full_like(self.rgb,255)
            r=audit_motion_continuity(**self.args(fs))
            self.assertEqual(r['gates']['G2']['status'],'FAIL',r)
    def test_spatial_orphan_equal_component_counts(self):
        a=self.rgb.copy();a[900:905,600:605]=0
        b=self.rgb.copy();b[950:955,650:655]=0
        fs=[a]*45;fs[15]=b;fs[16]=b
        r=audit_motion_continuity(**self.args(fs))
        self.assertEqual(r['gates']['G2']['status'],'FAIL')
    def test_declared_reveal_exempts_only_masked_rogue(self):
        b=self.rgb.copy();b[900:905,600:605]=0
        fs=[self.rgb]*45;fs[15]=b
        d=self.args(fs);allow=np.zeros_like(self.mask);allow[900:905,600:605]=True
        d['intended_reveals']=[{'frames':[15],'mask':allow,'reason':'intentional accent flash'}]
        r=audit_motion_continuity(**d)
        self.assertEqual(r['gates']['G2']['status'],'PASS',r)
    def test_wrong_final_fails_g3(self):
        d=self.args();d['target_logo_mask']=np.roll(self.mask,5,axis=1)
        r=audit_motion_continuity(**d)
        self.assertEqual(r['gates']['G3']['status'],'FAIL')
    def test_gray_background_fails_and_missing_is_unverified(self):
        gray=self.rgb.copy();gray[10:120,10:120]=240
        r=audit_motion_continuity(**self.args([gray]*45))
        self.assertEqual(r['gates']['G4']['status'],'FAIL')
        d=self.args();d.pop('background_masks');r=audit_motion_continuity(**d)
        self.assertEqual(r['gates']['G4']['status'],'UNVERIFIED')
    def test_editorial_not_forced_white(self):
        d=self.args();d['scene_types']=['editorial']*45;d['background_masks']=None
        r=audit_motion_continuity(**d)
        self.assertEqual(r['gates']['G4']['status'],'PASS')
    def test_vfr_framing_and_short_hold_fail_g5(self):
        d=self.args();d['timestamps'][12]+=.002
        self.assertEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'FAIL')
        d=self.args();im=np.zeros_like(self.mask);im[50:60,50:60]=True;d['icon_masks']=[im]*45
        self.assertEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'FAIL')
        d=self.args([self.rgb]*20)
        self.assertEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'FAIL')
    def test_missing_timestamp_and_icon_evidence_not_pass(self):
        for name in ['timestamps','icon_masks']:
            d=self.args();d.pop(name)
            self.assertNotEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'PASS')
    def test_g6_rejects_stale_visual_or_missing_rationale(self):
        d=self.args();d['visual_review']['frame_digest']='stale'
        self.assertEqual(audit_motion_continuity(**d)['gates']['G6']['status'],'UNVERIFIED')
        d=self.args();d.pop('selection_rationale')
        self.assertEqual(audit_motion_continuity(**d)['gates']['G6']['status'],'UNVERIFIED')
    def test_declared_cut_requires_reason(self):
        d=self.args();d['cut_boundaries']=[{'frame':10,'reason':''}]
        with self.assertRaises(ValueError):audit_motion_continuity(**d)
    def test_repairs_bounded_and_no_export_on_failure(self):
        calls=[]
        def render(attempt,prescription):
            calls.append(attempt);d=self.args();d.pop('visual_review');return d
        def export(*args):raise AssertionError('export before gates')
        r=audited_export(render,export,repair=lambda report,n:{'action':'fix','pass':n},max_repair_passes=2)
        self.assertFalse(r['exported']);self.assertEqual(calls,[0,1,2])
    def test_repeated_repair_stops(self):
        def render(*_):d=self.args();d.pop('visual_review');return d
        r=audited_export(render,lambda *_:None,repair=lambda *_:{'same':'prescription'})
        self.assertEqual(len(r['attempts']),2)
        self.assertFalse(r['exported'])
    def test_successful_export_and_missing_file_rejected(self):
        import cv2
        dest=Path(tempfile.mkdtemp(dir=WORK))/'actual.mp4'
        def export(artifact,report):
            writer=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),60,(1080,1920))
            self.assertTrue(writer.isOpened())
            for frame in artifact['frames']:writer.write(cv2.cvtColor(frame,cv2.COLOR_RGB2BGR))
            writer.release();return dest
        r=audited_export(lambda *_:self.args(),export,output_path=dest)
        self.assertTrue(r['exported']);self.assertEqual(r['container_decode']['decoded_frames'],45)
        with self.assertRaises(ValueError):audited_export(lambda *_:self.args(),export,output_path=dest)
        bad=dest.parent/'fake.mp4'
        def fake(*_):bad.write_bytes(b'not video');return bad
        with self.assertRaises(ValueError):audited_export(lambda *_:self.args(),fake,output_path=bad)
        missing=dest.parent/'missing.mp4'
        with self.assertRaises(ValueError):audited_export(lambda *_:self.args(),lambda *_:missing,output_path=missing)
    def test_RGBA_composited_on_white_and_wordmark_not_icon_safe_box(self):
        rgba=np.zeros((1920,1080,4),np.uint8);rgba[840:870,525:555,3]=255
        d=self.args([rgba]*45)
        self.assertTrue(audit_motion_continuity(**d)['passed'])
        extended=self.rgb.copy();extended[1400:1420,60:1020]=0
        mask=np.mean(extended,axis=2)<128
        d=self.args([extended]*45);d['target_logo_mask']=mask;d['background_masks']=[~mask]*45
        d['visual_review']['frame_digest']=frame_evidence_digest(d['frames'],mask,'abc123')
        self.assertEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'PASS')
    def test_moving_last_frame_does_not_count_as_settle(self):
        changed=self.rgb.copy();changed[840,525]=255
        d=self.args([self.rgb]*44+[changed])
        self.assertEqual(audit_motion_continuity(**d)['gates']['G5']['status'],'FAIL')
    def test_successful_repair_rerenders_before_export(self):
        import cv2
        attempts=[];dest=Path(tempfile.mkdtemp(dir=WORK))/'repaired.mp4'
        def render(attempt,prescription):
            attempts.append(attempt)
            d=self.args()
            if attempt==0:d.pop('visual_review')
            else:self.assertEqual(prescription,{'action':'obtain current visual review'})
            return d
        def export(artifact,report):
            writer=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),60,(1080,1920))
            for frame in artifact['frames']:writer.write(cv2.cvtColor(frame,cv2.COLOR_RGB2BGR))
            writer.release();return dest
        r=audited_export(render,export,repair=lambda *_:{'action':'obtain current visual review'},output_path=dest)
        self.assertTrue(r['exported']);self.assertEqual(attempts,[0,1])
    def test_valid_MP4_cannot_replace_audited_logo_with_blank_frames(self):
        import cv2
        dest=Path(tempfile.mkdtemp(dir=WORK))/'blank.mp4'
        def export(artifact,report):
            writer=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),60,(1080,1920))
            for _ in artifact['frames']:writer.write(np.full_like(self.rgb,255))
            writer.release();return dest
        with self.assertRaisesRegex(ValueError,'content|target'):
            audited_export(lambda *_:self.args(),export,output_path=dest)
    def test_valid_MP4_cannot_recolor_audited_ink(self):
        import cv2
        dest=Path(tempfile.mkdtemp(dir=WORK))/'recolor.mp4'
        def export(artifact,report):
            writer=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),60,(1080,1920))
            red=self.rgb.copy();red[self.mask]=[255,0,0]
            for _ in artifact['frames']:writer.write(cv2.cvtColor(red,cv2.COLOR_RGB2BGR))
            writer.release();return dest
        with self.assertRaisesRegex(ValueError,'content'):
            audited_export(lambda *_:self.args(),export,output_path=dest)
    def test_bad_input_rejected(self):
        with self.assertRaises(ValueError):audit_motion_continuity([],self.mask)
        with self.assertRaises(ValueError):audit_motion_continuity([self.rgb.astype(float)],self.mask)

if __name__=='__main__':unittest.main()
