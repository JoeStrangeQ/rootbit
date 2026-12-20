// Isolated launcher for the full CLI. The adjacent CPython runtime is bundled.
#include <wchar.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <limits.h>
#include <string.h>
extern void Py_Initialize(void);
extern int Py_FinalizeEx(void);
extern void Py_SetPath(const wchar_t *);
extern void PySys_SetArgvEx(int,wchar_t**,int);
extern wchar_t *Py_DecodeLocale(const char *,size_t *);
extern int PyRun_SimpleString(const char *);
extern int Py_NoSiteFlag,Py_IsolatedFlag,Py_IgnoreEnvironmentFlag,Py_DontWriteBytecodeFlag;
int main(int argc,char **argv){
 char file[PATH_MAX],path[PATH_MAX*4];
 ssize_t n=readlink("/proc/self/exe",file,sizeof(file));
 if(n<=0||n==sizeof(file))return 1;
 file[n]=0;
 *strrchr(file,'/')=0;
 if(strchr(file,':'))return 2;
 int size=snprintf(path,sizeof(path),"%s/stdlib.zip:%s/modules:%s/rootbit.pyz",file,file,file);
 if(size<0 || (size_t)size>=sizeof(path))return 2;
 wchar_t *paths=Py_DecodeLocale(path,NULL);
 if(!paths)return 2;
 Py_NoSiteFlag=Py_IsolatedFlag=Py_IgnoreEnvironmentFlag=Py_DontWriteBytecodeFlag=1;
 Py_SetPath(paths);
 Py_Initialize();
 wchar_t **args=calloc(argc+1,sizeof(*args));if(!args)return 3;
 for(int i=0;i<argc;i++)if(!(args[i]=Py_DecodeLocale(argv[i],NULL)))return 3;
 PySys_SetArgvEx(argc,args,0);
 int ret=PyRun_SimpleString("from rootbit import main\nmain()\n");
 return (Py_FinalizeEx()||ret)?1:0;
}
