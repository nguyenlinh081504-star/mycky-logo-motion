"""State/input boundary checks independent of the media encoders."""
import contextlib,io,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from agent import orchestrator as o
from agent.common import load_json,write_json
from agent.state_validation import validate_state

class StateMachineGuards(unittest.TestCase):
 def setUp(self):
  root=os.environ.get('MYCKY_TEST_SCRATCH');self.t=tempfile.TemporaryDirectory(dir=root);self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.logo=self.root/'logo.png';Image.new('RGB',(16,16),'black').save(self.logo)
 def setup_job(self,annotations=None):
  v=self.root/'old.mp4';v.write_bytes(b'fixture-not-decoded');r=o.init_job(self.logo,self.root/'job',candidate=v,annotations=annotations,memory_dir=self.root/'memory');path=Path(r['job_state']);s=load_json(path);a=self.root/'anatomy.json';write_json(a,{'counters_count':2});s['artifacts']['anatomy']=str(a);return path,s
 def native_pause(self,path,state):
  qa={'passed':False,'failures':[{'code':'COUNTER_COLLAPSE'}],'fps':60,'metrics':{},'morph_window':{'start_frame':0,'end_frame':60,'duration_s':1}}
  action={'code':'COUNTER_COLLAPSE','prescription':'pair','fingerprint':'fixture','parameters':{},'automatic':False}
  with patch('agent.self_critique.analyze_video',return_value=qa) as analyze,patch('agent.repair_planner.plan_repairs',return_value={'status':'REPAIR_PLANNED','actions':[action]}),patch('agent.repair_planner.execute_repair',return_value={'status':'NEEDS_RENDER_INPUT','output':None,'report':{'reason':'anchors needed'}}):
   o._candidate_qa(path,state,path.parent);return analyze.call_args
 def test_unannotated_target_counters_do_not_freeze_source_topology(self):
  path,s=self.setup_job();call=self.native_pause(path,s);self.assertIsNone(call.kwargs['expected_counters'])
 def test_resume_preserves_successful_working_candidate(self):
  path,s=self.setup_job();current=self.root/'successful-sdf.mp4';current.write_bytes(b'fixture-not-decoded');s['artifacts']['working_candidate']=str(current);call=self.native_pause(path,s);self.assertEqual(call.args[0],str(current))
 def test_resume_uses_adjusted_working_morph_window(self):
  path,state=self.setup_job();state['config']['morph_window']=[20,51];state['config']['working_morph_window']=[20,86]
  call=self.native_pause(path,state);self.assertEqual(call.kwargs['morph_window'],[20,86])
 def test_schema_rejects_unknown_and_impossible_status(self):
  path,s=self.setup_job();s['unrecognized']=True
  with self.assertRaises(ValueError):validate_state(s)
  s.pop('unrecognized');s['status']='COMPLETED'
  with self.assertRaises(ValueError):validate_state(s)
 def test_cli_summary_is_json_and_missing_args_are_json_errors(self):
  script=Path(o.__file__);r=subprocess.run([sys.executable,'-B',str(script),'capabilities'],capture_output=True,text=True);self.assertEqual(r.returncode,0);payload=json.loads(r.stdout);self.assertEqual(payload['version'],'4.5');self.assertLess(len(r.stdout),1500)
  r=subprocess.run([sys.executable,'-B',str(script),'run'],capture_output=True,text=True);self.assertNotEqual(r.returncode,0);self.assertEqual(json.loads(r.stderr)['status'],'ERROR');self.assertEqual(r.stdout,'')
 def test_verified_candidate_cannot_change_before_packaging(self):
  path,state=self.setup_job();contract=self.root/'contract.json';write_json(contract,{'candidates':[{'id':'F01','formula_ids':['F01']}]})
  state['stage']=4;state['config']['selected_candidate']='F01';state['artifacts'].update(motion_contract=str(contract),verified_candidate=state['config']['candidate'],verified_candidate_sha256='0'*64);write_json(path,state)
  with patch('agent.tiktok_packager.package_single',return_value={'passed':False}),self.assertRaisesRegex(ValueError,'candidate changed'):
   o.run_job(path)
 def test_candidate_lookup_returns_slice_without_catalog_dump(self):
  self.assertTrue(callable(getattr(o,'lookup_candidate',None)),'Token-efficient candidate lookup missing')
  path,state=self.setup_job();contract=self.root/'lookup-contract.json';write_json(contract,{'candidates':[{'id':'F74','formula_ids':['F74'],'score':90,'operators':['SLIDE_ABSORB'],'stroke_map':[]}]});state['artifacts']['motion_contract']=str(contract);write_json(path,state)
  result=o.lookup_candidate(path,'F74');self.assertEqual(result['candidate']['id'],'F74');self.assertLess(len(json.dumps(result)),4000);self.assertTrue(result['references_to_read']);self.assertTrue(all('formulas.json' not in x for x in result['references_to_read']))
 def test_root_agents_is_short_and_cli_first(self):
  text=(Path(o.__file__).parent.parent/'AGENTS.md').read_text('utf-8');self.assertLess(len(text.splitlines()),50);self.assertIn('orchestrator.py',text);self.assertIn('references_to_read',text)

if __name__=='__main__':unittest.main(verbosity=2)