from workloads import GROUPS
import ast,operator
ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.floordiv,ast.Mod:operator.mod,ast.BitAnd:operator.and_,ast.BitOr:operator.or_,ast.BitXor:operator.xor,ast.Gt:operator.gt,ast.Lt:operator.lt,ast.GtE:operator.ge}
def ref(n):
 if isinstance(n,ast.IfExp):return ref(n.body if ref(n.test) else n.orelse)
 if isinstance(n,ast.Name):return env[n.id]
 if isinstance(n,ast.Constant):return n.value
 if isinstance(n,ast.Compare):return ops[type(n.ops[0])](ref(n.left),ref(n.comparators[0]))
 return ops[type(n.op)](ref(n.left),ref(n.right))
for group,rows in GROUPS.items():
 for op,(name,e) in enumerate(rows):
  for case,t in enumerate([(17,23,100,90),(99,7,3,4),(1,1,1,0),(10000,9999,9000,10000),(5000,5000,10000,4000),(1,10000,1,10000),(10000,10000,10000,10000)]):
   env=dict(zip("xyzv",t))
   print(group,name,op,case,*t,ref(ast.parse(e,mode="eval").body),sep=",")
