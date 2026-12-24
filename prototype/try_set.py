"""try_set.py PROJECT module.NAME=VALUE[,..] FIRST COUNT JOBS : match harness with settings patched in every worker."""
import sys, importlib, ast
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,sys.argv[1])
def install(spec):
    for item in filter(None,spec.split(",")):
        name,val=item.split("="); mod,attr=name.rsplit(".",1); m=importlib.import_module(mod); assert hasattr(m,attr),name; setattr(m,attr,ast.literal_eval(val))
if __name__=="__main__":
    import sim_match_harness as h, functools
    orig=ProcessPoolExecutor; h.ProcessPoolExecutor=functools.partial(orig,initializer=install,initargs=(sys.argv[2],))
    install(sys.argv[2]); sys.argv=["x","--count",sys.argv[4],"--seed",sys.argv[3],"--half-minutes","2","--jobs",sys.argv[5]]; h.main()
