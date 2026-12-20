# One row per program. Each expression uses unsigned 64-bit values.
GROUPS = {
 "arithmetic": [("add","x+y"),("multiply","x*y"),("divide","x/y"),("remainder","x%y")],
 "flags": [("intersection","x&y"),("union","x|y"),("toggle","x^y"),("select bits","(x&z)|(y&(65535^z))")],
 "order": [("minimum","x if x<y else y"),("maximum","x if x>y else y"),("distance","x-y if x>=y else y-x"),("cap sum","x+y if x+y<z else z")],
 "pricing": [("constant product out","x*y/(z+x)"),("fee in bps","x*y/10000"),("gross up","(x*10000+y-1)/y"),("price impact bps","x*10000/(x+y)")],
 "ledger": [("credit","v+x"),("debit floor","v-x if v>=x else 0"),("interest","v+v*y/10000"),("masked update","v^((v^x)&y)")],
 "allocation": [("pro rata","x*y/z"),("round up shares","(x*y+z-1)/z"),("linear vesting","x if y>=z else x*y/z"),("split remainder","x-(x/y)*y")],
 "statistics": [("mean","(x+y+z)/3"),("weighted mean","(x*y+v*z)/(y+z)"),("squared norm","x*x+y*y+z*z"),("moving average","(v*3+x)/4")],
 "risk": [("utilization","x*10000/(y+z)"),("health threshold","1 if x*y>=z*10000 else 0"),("reserve shortfall","x+y-v if x+y>v else 0"),("haircut","x*(10000-y)/10000")]
}
