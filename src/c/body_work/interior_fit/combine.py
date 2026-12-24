from context import *
from merge import merge
step=int(sys.argv[1]);stage_input(step-1)
r=Path('work')/('assembled'+str(step));merge(r,Path(os.environ['BUILD_INPUT']),*sys.argv[2:])
