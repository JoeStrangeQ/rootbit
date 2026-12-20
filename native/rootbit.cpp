// Python-free experimental scalar backend. Direct checked sBPFv3 emission.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <filesystem>
using namespace std;
using Line=vector<string>;
using Bytes=vector<uint8_t>;
static void need(bool ok,string msg="invalid syntax"){if(!ok)throw runtime_error(msg);}
static bool id(char c){return isalnum((unsigned char)c)||c=='_';}
static void name(const string&s){need(!s.empty() && !isdigit(s[0]) && all_of(s.begin(),s.end(),id),"invalid identifier");}
static Line lex(string s){
 Line v;
 for(size_t i=0;i<s.size();){
   if(s[i]=='#')break;
   if(isspace((unsigned char)s[i])){i++;continue;}
   size_t j=i++;
   if(id(s[j]))while(i<s.size()&&(id(s[i])||s[i]=='.'))i++;
   else if(i<s.size()&&s[i]=='='&&string("!<>=").find(s[j])!=string::npos)i++;
   v.push_back(s.substr(j,i-j));
 }
 need(v.size()<=512,"line too long");return v;
}
static void bytes(Bytes&v,uint64_t n,int width){while(width--){v.push_back(n&255);n>>=8;}}
struct Ins {int op,d,s,off;uint32_t arg;};
struct Loc {int base,offset,width;bool writable;};
struct Block{int jump;bool alt;map<string,Loc> env;int stack;};
struct Compiler {
 vector<Ins> code;
 vector<int> errors;
 vector<Block> blocks;
 map<string,Loc> vars;
 int frame=0,ilen=0,size=0,line=0;
 bool started=false,gotInput=false,hasAccount=false,complete=false;
 string account;
 void emit(int op,int d=0,int s=0,int off=0,uint32_t arg=0){
   need(code.size()<32000 && off>=-32768 && off<=32767,"program limit"); code.push_back({op,d,s,off,arg});
 }
 void patch(int j){code.at(j).off=int(code.size())-j-1;}
 void reject(int op,int reg,uint32_t k=0,int src=0){errors.push_back(code.size());emit(op,reg,src,0,k);}
 void load(int dest,Loc v){emit(v.width==8?0x79:0x71,dest,v.base,v.offset);}
 void store(Loc v){emit(v.width==8?0x7b:0x73,v.base,2,v.offset);}
 void insert(string key,Loc v){need(vars.emplace(key,v).second,"duplicate variable");}
 Loc slot(){frame+=8;need(frame<=4096,"stack limit");return {10,-frame,8,false};}
 void immediate(uint64_t val,int dst=2){if(val<2147483648ULL)emit(0xb7,dst,0,0,val);else{emit(0x18,dst,0,0,val);emit(0,0,0,0,val>>32);}}
 void guard(int off,int width,uint32_t val){load(2,{1,off,width,false});reject(0x55,2,val);}
 void begin(const Line&v){
   need(v.size()>=6 && !hasAccount);name(v[1]);account=v[1];need(!vars.count(account));
   int i=2;bool signer=v.at(i)=="signer";if(signer)i++;
   need(v.at(i++)=="mut" && v.at(i++)=="owned","native backend requires mut owned");
   for(;i<int(v.size());i+=3){
     name(v[i]);need(v.at(i+1)==":" && v.at(i+2)=="u64","state must use u64");
     insert(account+"."+v[i],{1,96+size,8,true});size+=8;
   }
   need(size>0);
   int off=10344+size;
   guard(0,8,1);if(signer)guard(9,1,1);guard(10,1,1);guard(88,8,size);guard(off,8,ilen);
   off+=8;
   for(int j=0;j<32;j+=8){load(2,{1,48+j,8,false});load(3,{1,off+ilen+j,8,false});reject(0x5d,2,0,3);}
   for(auto& [k,l]:vars)if(!l.writable)l.offset+=off;
   hasAccount=true;
 }
 static int precedence(string t){
   if(t=="|")return 1;if(t=="^")return 2;if(t=="&")return 3;
   if(t=="+"||t=="-")return 4;if(t=="*"||t=="/"||t=="%")return 5;return -1;
 }
 // A single leaf can load into a spare register without spilling the left operand.
 bool leaf(const Line&v,size_t i,size_t end,int dest){
   if(i>=end)return false;
   const auto &t=v[i];
   if(vars.count(t)){load(dest,vars.at(t));return true;}
   if(t.size()>20||t.find_first_not_of("0123456789")!=string::npos)return false;
   immediate(stoull(t),dest);return true;
 }
 void expr(const Line&v,size_t&i,size_t end,int min=0,int depth=0){
   need(i<end&&depth<64,"expected expression");auto t=v.at(i++);
   if(t=="("){expr(v,i,end,0,depth+1);need(i<end&&v.at(i++)==")");}
   else if(isdigit(t[0])){need(t.size()<=20 && t.find_first_not_of("0123456789")==string::npos);immediate(stoull(t));}
   else{need(vars.count(t),"unknown value "+t);load(2,vars.at(t));}
   while(i<end&&precedence(v[i])>=min){
     string op=v.at(i++);
     if((i+1>=end||precedence(v[i+1])<=precedence(op))&&leaf(v,i,end,3))i++;
     else{
       auto l=slot();store(l);expr(v,i,end,precedence(op)+1,depth+1);
       emit(0xbf,3,2);load(2,l);frame-=8;
     }
     static const map<string,int> ops={{"+",15},{"-",31},{"*",47},{"/",63},{"%",159},{"&",95},{"|",79},{"^",175}};
     if(op=="-")reject(0xad,2,0,3);
     if(op=="/"||op=="%")reject(0x15,3);
     if(op=="*"){emit(0x15,3,0,3);emit(0xb7,4,0,0,0xffffffff);emit(63,4,3);reject(0x2d,2,0,4);}
     emit(ops.at(op),2,3);
     if(op=="+")reject(0xad,2,0,3);
   }
 }
 void row(const Line&v){
   if(v.empty())return;
   need(!complete,"after accept");
   string h=v[0];
   if(!started){need(h=="program"&&v.size()==2);name(v[1]);started=true;return;}
   if(h=="input"){
     need(!gotInput&&!hasAccount);gotInput=true;
     for(size_t i=1;i<v.size();i+=3){
       name(v[i]);need(v.at(i+1)==":"&&(v.at(i+2)=="u8"||v.at(i+2)=="u64"));
       int w=v.at(i+2)=="u8"?1:8;insert(v[i],{1,ilen,w,false});ilen+=w;
     }return;
   }
   if(h=="account"){begin(v);return;}
   need(hasAccount,"expected one fixed state account");
   if(h=="accept"){need(v.size()==1&&blocks.empty());complete=true;return;}
   if(h=="if"||h=="require"){
     size_t i=1,n=v.size();
     while(i<n&&v[i]=="("&&v[n-1]==")"){
       int dep=0;size_t k=i;
       do{dep+=(v[k]=="(")-(v[k]==")");k++;}while(dep&&k<n);
       if(k!=n||dep)break;
       i++;n--;
     }
     expr(v,i,n);
     static const map<string,int> cmp={{"==",0x5d},{"!=",0x1d},{"<",0x3d},{"<=",0x2d},{">",0xbd},{">=",0xad}};
     int op=cmp.at(v.at(i++));
     if(i+1==n&&leaf(v,i,n,3)){
       static const map<int,int> reverse={{0x5d,0x5d},{0x1d,0x1d},{0x3d,0xbd},{0xbd,0x3d},{0x2d,0xad},{0xad,0x2d}};
       op=reverse.at(op);
     }else{
       auto l=slot();store(l);expr(v,i,n);need(i==n);load(3,l);frame-=8;
     }
     if(h=="require")reject(op,3,0,2);
     else{need(blocks.size()<64);blocks.push_back({int(code.size()),false,vars,frame});emit(op,3,2);}
     return;
   }
   if(h=="else"||h=="end"){
     need(!blocks.empty()&&v.size()==1);
     auto b=blocks.back();blocks.pop_back();vars=b.env;frame=b.stack;
     if(h=="else"){need(!b.alt);blocks.push_back({int(code.size()),true,vars,frame});emit(5);}
     patch(b.jump);return;
   }
   bool decl=h=="let"||h=="var";size_t i=decl?2:1;need(v.at(i++)=="=");
   expr(v,i,v.size());need(i==v.size());
   if(decl){name(v[1]);need(v[1]!=account);auto l=slot();l.writable=h=="var";insert(v[1],l);store(l);}
   else{need(vars.count(h)&&vars.at(h).writable,"read only");store(vars.at(h));}
 }
 Bytes finish(){
   need(complete,"missing accept");emit(0xb7,0);emit(0x95);
   for(int j:errors)patch(j);
   emit(0xb7,0,0,0,1);emit(0x95);
   Bytes out={127,'E','L','F',2,1,1};out.resize(16);
   const uint64_t base=1ULL<<32,sz=code.size()*8;
   auto w=[&](uint64_t n,int k){bytes(out,n,k);};
   w(3,2);w(247,2);w(1,4);w(base,8);w(64,8);w(0,8);w(3,4);w(64,2);w(56,2);w(1,2);w(0,6);
   w(1,4);w(1,4);w(120,8);w(base,8);w(base,8);w(sz,8);w(sz,8);w(8,8);
   for(auto a:code){w(a.op,1);w(a.d|(a.s<<4),1);w(a.off,2);w(a.arg,4);}
   return out;
 }
};
int main(int argc,char**argv){
 Compiler c;
 try{
   if(argc==2&&string(argv[1])=="--version"){cout<<"Rootbit native scalar 2.5.0\n";return 0;}
   need(argc==4&&string(argv[2])=="-o","usage: rootbit-native FILE.root -o FILE.so");
   need(filesystem::file_size(argv[1])<=1048576,"input too large");
   need(!filesystem::exists(argv[3])||!filesystem::equivalent(argv[1],argv[3]),"choose a separate output");
   ifstream in(argv[1]); string s;while(getline(in,s)){c.line++;c.row(lex(s));}
   need(in.eof(),"read failed");auto e=c.finish();ofstream file(argv[3],ios::binary);file.write((char*)e.data(),e.size());file.close();need(bool(file),"write failed");
 }catch(exception&e){cerr<<"line "<<c.line<<" "<<e.what()<<"\n";return 1;}
}
