import ast, importlib, pathlib, sqlite3, subprocess, sys, tempfile, types, unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).parent/'candidate'
sys.path.insert(0,str(ROOT))
from inference_control_store import InferenceControlStore
class Checks(unittest.TestCase):
    def test_terminal_prestart_no_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=InferenceControlStore(pathlib.Path(tmp)/'control.db')
            rid='a'*32; f='b'*64; o='c'*64
            out=store.record_prestart_failure(rid,f,o,reason='backend_generation_timeout')
            self.assertEqual(out['status'],'FAILED')
            self.assertIsNone(out['usage'])
            self.assertIsNone(out['response_digest'])
            self.assertFalse(store.begin(rid,f,o)['start'])
            self.assertEqual(store.owned_status(rid,f,o)['status'],'FAILED')
            with self.assertRaises(ValueError):
                store.record_prestart_failure(rid,'d'*64,o,reason='backend_generation_timeout')
            active='e'*32
            self.assertTrue(store.begin(active,f,o)['start'])
            self.assertEqual(store.record_prestart_failure(active,f,o,reason='backend_generation_timeout')['status'],'RUNNING')
            with sqlite3.connect(store.path) as db:
                self.assertEqual(db.execute('select count(*) from wrapper_prestart_failures').fetchone()[0],1)
    def test_generation_timeout_retry(self):
        tree=ast.parse((ROOT/'server.py').read_text())
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='ollama_generation')
        env={'subprocess':subprocess};exec(compile(ast.Module(body=[node],type_ignores=[]),'server.py','exec'),env)
        with patch.object(subprocess,'run',side_effect=[subprocess.TimeoutExpired('fixture',3),types.SimpleNamespace(stdout='123\n456\n')]) as run:
            self.assertEqual(env['ollama_generation'](),{'service':'ollama.service','pid':123,'start_monotonic':456})
            self.assertEqual([x.kwargs['timeout'] for x in run.call_args_list],[3,6])
    def test_future_prestart_failure_no_model_call(self):
        fake={name:types.ModuleType(name) for name in ('context_budget','profile_policy','tool_runtime')}
        fake['context_budget'].estimate_context=lambda *a,**k: None
        fake['context_budget'].require_output_room=lambda *a,**k: None
        fake['profile_policy'].resolve_profile=lambda _:types.SimpleNamespace(context_tokens=12288)
        fake['tool_runtime'].native_turn=lambda *a,**k:self.fail('model invoked before reservation')
        with patch.dict(sys.modules,fake):
            mod=importlib.import_module('wrapper_inference')
            with tempfile.TemporaryDirectory() as tmp:
                store=InferenceControlStore(pathlib.Path(tmp)/'control.db')
                payload={'messages':[],'tools':[],'max_tokens':1}
                data={**payload,'request_id':'f'*32,'request_fingerprint':mod._digest(payload),'owner_generation':'c'*64}
                def timeout():raise subprocess.TimeoutExpired('fixture',6)
                out=mod.infer(None,data,store,timeout)
                self.assertEqual(out['control']['status'],'FAILED')
if __name__=='__main__':unittest.main()
