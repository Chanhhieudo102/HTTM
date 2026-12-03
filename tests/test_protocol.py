import importlib.util,pathlib,tempfile,unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('common',ROOT/'ckp_uld/common.py')
common=importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name]=common
spec.loader.exec_module(common)

class ProtocolTests(unittest.TestCase):
    def test_manifest_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)
            common.write_splits(path,{'train':[{'id':'a','text':'original'}]}, {})
            self.assertEqual(common.load_split(path,'train')[0]['id'],'a')
            (path/'train.jsonl').write_text('{"id":"a","text":"changed"}\n')
            with self.assertRaises(ValueError): common.load_split(path,'train')

    def test_changed_config_cannot_reuse_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            first=common.Run(tmp,mode='full',name='check',uld_weight=.5)
            first.bind()
            with self.assertRaises(ValueError): common.Run(tmp,mode='full',name='check',uld_weight=1.5).bind()

    def test_invalid_batch_rejected(self):
        with self.assertRaises(ValueError): common.Run('runs',num_gpus=2,batch_size=3,global_batch_size=64)

if __name__=='__main__': unittest.main()
