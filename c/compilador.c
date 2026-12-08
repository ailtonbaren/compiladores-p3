/* Compilador de um subconjunto de Portugol para Python 3.
 * Versao independente, escrita em C, para comparacao com ../compilador.py. */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>

#define MAXTOK 4096
#define MAXTEXT 256
#define MAXSYM 256
#define MAXCODE 1024

typedef struct { char kind[MAXTEXT], value[MAXTEXT]; int line; } Token;
typedef struct { char name[MAXTEXT], type[MAXTEXT]; } Symbol;
typedef struct { char type[MAXTEXT], code[MAXCODE]; int line; } Expr;

static Token tok[MAXTOK]; static int ntok, pos;
static Symbol sym[MAXSYM]; static int nsym;
static FILE *out; static int indent;

static void fail(const char *msg, int line) { fprintf(stderr, "Erro: linha %d: %s\n", line, msg); exit(1); }
static int iskind(const char *k) { return strcmp(tok[pos].kind, k) == 0; }
static int accept(const char *k) { if (iskind(k)) { pos++; return 1; } return 0; }
static Token need(const char *k) { if (!iskind(k)) { char m[300]; snprintf(m, sizeof m, "esperado %s, encontrado %s", k, tok[pos].value); fail(m, tok[pos].line); } return tok[pos++]; }

static int keyword(const char *s) {
    const char *ks[] = {"algoritmo","inicio","fimalgoritmo","var","inteiro","real","caractere","literal","logico","leia","escreva","se","entao","senao","fimse","enquanto","faca","fimenquanto","para","de","ate","fimpara","verdadeiro","falso","e","ou","nao",NULL};
    for (int i=0; ks[i]; i++) if (!strcmp(s,ks[i])) return 1;
    return 0;
}

static void addtok(const char *kind, const char *value, int line) {
    if (ntok >= MAXTOK) fail("programa grande demais", line);
    snprintf(tok[ntok].kind, MAXTEXT, "%s", kind); snprintf(tok[ntok].value, MAXTEXT, "%s", value); tok[ntok++].line=line;
}

static void lex(const char *s) {
    int i=0, line=1; char buf[MAXTEXT];
    while (s[i]) {
        if (s[i]==' ' || s[i]=='\t' || s[i]=='\r') { i++; continue; }
        if (s[i]=='\n') { line++; i++; continue; }
        if (s[i]=='/' && s[i+1]=='/') { while (s[i] && s[i]!='\n') i++; continue; }
        if (s[i]=='/' && s[i+1]=='*') { i+=2; while (s[i] && !(s[i]=='*'&&s[i+1]=='/')) { if(s[i++]=='\n') line++; } if(!s[i]) fail("comentario nao terminado",line); i+=2; continue; }
        if (isalpha((unsigned char)s[i]) || s[i]=='_') { int a=i; while(isalnum((unsigned char)s[i])||s[i]=='_') i++; int n=i-a; if(n>=MAXTEXT)n=MAXTEXT-1; for(int j=0;j<n;j++)buf[j]=tolower((unsigned char)s[a+j]); buf[n]=0; addtok(keyword(buf)?buf:"ID",buf,line); continue; }
        if (isdigit((unsigned char)s[i])) { int a=i; while(isdigit((unsigned char)s[i]))i++; if(s[i]=='.'){i++;while(isdigit((unsigned char)s[i]))i++;} int n=i-a;if(n>=MAXTEXT)n=MAXTEXT-1;memcpy(buf,s+a,n);buf[n]=0;addtok(strchr(buf,'.')?"REAL":"INT",buf,line);continue; }
        if (s[i]=='"' || s[i]=='\'') { char q=s[i++]; int n=0, start=line; while(s[i]&&s[i]!=q){if(s[i]=='\n')line++;if(n<MAXTEXT-1)buf[n++]=s[i];i++;}if(!s[i])fail("literal nao terminado",start);i++;buf[n]=0;addtok("STRING",buf,start);continue; }
        char two[3]={s[i],s[i+1],0}; if(!strcmp(two,"<-")||!strcmp(two,">=")||!strcmp(two,"<=")||!strcmp(two,"==")||!strcmp(two,"!=")){addtok(two,two,line);i+=2;continue;}
        if(strchr("+-*/(){}:;,=<>",s[i])){char one[2]={s[i],0};addtok(one,one,line);i++;continue;}
        snprintf(buf,sizeof buf,"caractere invalido: %c",s[i]);fail(buf,line);
    }
    addtok("EOF","",line);
}

static const char *findsym(const char *name) { for(int i=0;i<nsym;i++)if(!strcmp(sym[i].name,name))return sym[i].type; return NULL; }
static void emit(const char *fmt, ...) { va_list ap; va_start(ap,fmt); for(int i=0;i<indent;i++)fputs("    ",out); vfprintf(out,fmt,ap); fputc('\n',out); va_end(ap); }

static Expr expr(void);
static Expr primary(void) {
    Token t=tok[pos]; Expr e; e.line=t.line;
    if(accept("(")){e=expr();need(")");return e;}
    if(accept("INT")){strcpy(e.type,"inteiro");snprintf(e.code,MAXCODE,"%s",t.value);return e;}
    if(accept("REAL")){strcpy(e.type,"real");snprintf(e.code,MAXCODE,"%s",t.value);return e;}
    if(accept("STRING")){strcpy(e.type,"literal");snprintf(e.code,MAXCODE,"\"%s\"",t.value);return e;}
    if(accept("verdadeiro")){strcpy(e.type,"logico");strcpy(e.code,"True");return e;}
    if(accept("falso")){strcpy(e.type,"logico");strcpy(e.code,"False");return e;}
    if(accept("ID")){const char *type=findsym(t.value);if(!type)fail("variavel nao declarada",t.line);strcpy(e.type,type);strcpy(e.code,t.value);return e;}
    fail("expressao esperada",t.line); return e;
}
static Expr unary(void){ Expr e; if(iskind("-")||iskind("nao")){Token t=tok[pos++];Expr x=unary();if(!strcmp(t.value,"nao")){if(strcmp(x.type,"logico"))fail("'nao' exige logico",t.line);strcpy(e.type,"logico");snprintf(e.code,MAXCODE,"(not %s)",x.code);}else{if(strcmp(x.type,"inteiro")&&strcmp(x.type,"real"))fail("sinal exige numero",t.line);strcpy(e.type,x.type);snprintf(e.code,MAXCODE,"(-%s)",x.code);}return e;}return primary(); }
static Expr combine(Expr a, const char *op, Expr b, int line){Expr e; e.line=line; if(!strcmp(op,"e")||!strcmp(op,"ou")){if(strcmp(a.type,"logico")||strcmp(b.type,"logico"))fail("operador logico exige booleanos",line);strcpy(e.type,"logico");snprintf(e.code,MAXCODE,"(%s %s %s)",a.code,!strcmp(op,"e")?"and":"or",b.code);return e;} if(!strcmp(op,"==")||!strcmp(op,"!=")||!strcmp(op,">")||!strcmp(op,"<")||!strcmp(op,">=")||!strcmp(op,"<=")){strcpy(e.type,"logico");snprintf(e.code,MAXCODE,"(%s %s %s)",a.code,op,b.code);return e;} if((strcmp(a.type,"inteiro")&&strcmp(a.type,"real"))||(strcmp(b.type,"inteiro")&&strcmp(b.type,"real")))fail("operacao aritmetica exige numeros",line);strcpy(e.type,(!strcmp(op,"/")||!strcmp(a.type,"real")||!strcmp(b.type,"real"))?"real":"inteiro");snprintf(e.code,MAXCODE,"(%s %s %s)",a.code,op,b.code);return e;}
static Expr expr_level(int level){const char *ops[]={[0]="ou",[1]="e",[2]="== != > < >= <=",[3]="+ -",[4]="* /"};if(level==5)return unary();Expr a=expr_level(level+1);while(1){char op[4]={0};if(level<2){if(!iskind(ops[level]))break;strcpy(op,tok[pos].value);}else{if(!strstr(ops[level],tok[pos].kind))break;strcpy(op,tok[pos].kind);}int line=tok[pos].line;pos++;a=combine(a,op,expr_level(level+1),line);}return a;}
static Expr expr(void){return expr_level(0);}

static void statement(void);
static void block(const char **ends, int n){while(1){int stop=0;for(int i=0;i<n;i++)if(iskind(ends[i]))stop=1;if(stop||iskind("EOF"))return;statement();}}
static void statement(void){Token t=tok[pos];
    if(accept("ID")){const char *type=findsym(t.value);if(!type)fail("variavel nao declarada",t.line);if(!(accept("<-")||accept("=")))fail("esperado atribuicao",tok[pos].line);Expr e=expr();if(strcmp(type,e.type)&&!(strcmp(type,"real")==0&&strcmp(e.type,"inteiro")==0))fail("tipos incompatíveis na atribuicao",t.line);emit("%s = %s",t.value,e.code);accept(";");return;}
    if(accept("leia")){need("(");Token n=need("ID");const char *type=findsym(n.value);if(!type)fail("variavel nao declarada",n.line);need(")");const char *cast=!strcmp(type,"inteiro")?"int":!strcmp(type,"real")?"float":"str";emit("%s = %s(input())",n.value,cast);accept(";");return;}
    if(accept("escreva")){need("(");Expr e=expr();need(")");emit("print(%s)",e.code);accept(";");return;}
    if(accept("se")){need("(");Expr c=expr();need(")");if(strcmp(c.type,"logico"))fail("condicao deve ser logica",t.line);need("entao");emit("if %s:",c.code);indent++;const char *a[]={"senao","fimse"};block(a,2);indent--;if(accept("senao")){emit("else:");indent++;const char *b[]={"fimse"};block(b,1);indent--;}need("fimse");return;}
    if(accept("enquanto")){need("(");Expr c=expr();need(")");need("faca");emit("while %s:",c.code);indent++;const char *a[]={"fimenquanto"};block(a,1);indent--;need("fimenquanto");return;}
    if(accept("para")){Token n=need("ID");const char *type=findsym(n.value);if(!type||strcmp(type,"inteiro"))fail("variavel de para deve ser inteiro",n.line);need("de");Expr a=expr();need("ate");Expr b=expr();need("faca");emit("for %s in range(%s, %s + 1):",n.value,a.code,b.code);indent++;const char *ends[]={"fimpara"};block(ends,1);indent--;need("fimpara");return;}
    fail("comando inesperado",t.line);
}

static char *readall(const char *path){FILE *f=fopen(path,"rb");if(!f){perror(path);exit(1);}fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);char *s=calloc((size_t)n+1,1);fread(s,1,(size_t)n,f);fclose(f);return s;}
int main(int argc,char **argv){if(argc<2||argc>4){fprintf(stderr,"Uso: %s entrada.por [-o saida.py]\n",argv[0]);return 2;}const char *dest=argc==4&&!strcmp(argv[2],"-o")?argv[3]:"saida_c.py";char *source=readall(argv[1]);lex(source);free(source);pos=0;need("algoritmo");Token name=need("STRING");(void)name;accept("var");while(iskind("inteiro")||iskind("real")||iskind("caractere")||iskind("literal")||iskind("logico")){Token typ=tok[pos++];while(1){Token n=need("ID");if(findsym(n.value))fail("variavel declarada duas vezes",n.line);strcpy(sym[nsym].name,n.value);strcpy(sym[nsym++].type,typ.value);if(!accept(","))break;}accept(";");}need("inicio");out=fopen(dest,"w");if(!out){perror(dest);return 1;}fprintf(out,"# Gerado pelo compilador C Portugol -> Python\n\ndef main():\n");indent=1;for(int i=0;i<nsym;i++){const char *d=!strcmp(sym[i].type,"inteiro")?"0":!strcmp(sym[i].type,"real")?"0.0":!strcmp(sym[i].type,"logico")?"False":"''";emit("%s = %s",sym[i].name,d);}const char *end[]={"fimalgoritmo"};block(end,1);need("fimalgoritmo");fprintf(out,"\nif __name__ == '__main__':\n    main()\n");fclose(out);printf("Compilacao concluida: %s\n",dest);return 0;}
