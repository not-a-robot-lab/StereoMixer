// Small two-layer router for narrow boards. Every net is routed again and again; space that two nets both want gets more expensive each round, until nobody overlaps (the PathFinder method).
// in:  S w c vr ec viacost seed / outline polygon / pads: net x0 y0 x1 y1 layermask smd cornerradius      out: T net layer x0 y0 x1 y1 | V net x y | STATUS overlaps
#include <bits/stdc++.h>
using namespace std;typedef vector<pair<double,double>> Poly;
double S,w,c,vr,ec;int viac,seed,W,H;double X0,Y0;struct Pad{int n,m,smd;double x0,y0,x1,y1,r;};vector<Pad> P;Poly O;
int id(int x,int y,int l){return (l*H+y)*W+x;}
bool inside(double x,double y){bool r=false;for(size_t i=0,j=O.size()-1;i<O.size();j=i++){auto&a=O[i];auto&b=O[j];if((a.second>y)!=(b.second>y)&&x<(b.first-a.first)*(y-a.second)/(b.second-a.second)+a.first)r=!r;}return r;}
double edge(double x,double y){double d=1e9;for(size_t i=0,j=O.size()-1;i<O.size();j=i++){double ax=O[j].first,ay=O[j].second,bx=O[i].first-ax,by=O[i].second-ay,t=(bx||by)?max(0.,min(1.,((x-ax)*bx+(y-ay)*by)/(bx*bx+by*by))):0;d=min(d,hypot(x-ax-t*bx,y-ay-t*by));}return d;}
int main(){int no,np,nn;cin>>S>>w>>c>>vr>>ec>>viac>>seed>>no;O.resize(no);for(auto&p:O)cin>>p.first>>p.second;cin>>np>>nn;P.resize(np);for(auto&p:P)cin>>p.n>>p.x0>>p.y0>>p.x1>>p.y1>>p.m>>p.smd>>p.r;
 double x1=-1e9,y1=-1e9;X0=Y0=1e9;for(auto&p:O){X0=min(X0,p.first);Y0=min(Y0,p.second);x1=max(x1,p.first);y1=max(y1,p.second);}W=(x1-X0)/S+2;H=(y1-Y0)/S+2;int N=W*H*2;
 // static: who may use a cell: -2 everyone, -1 nobody, n only net n
 vector<int> ST(N,-2),SV(W*H,-2);auto own=[](int&o,int n){if(o==-2)o=n;else if(o!=n)o=-1;};
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){double px=X0+x*S,py=Y0+y*S;bool in=inside(px,py);double e=edge(px,py);if(!in||e<ec+w/2-1e-6){ST[id(x,y,0)]=ST[id(x,y,1)]=-1;}if(!in||e<ec+vr-1e-6)SV[y*W+x]=-1;
  for(auto&p:P){double d=hypot(max({p.x0-px,0.,px-p.x1}),max({p.y0-py,0.,py-p.y1}));if(d>2)continue;for(int l=0;l<2;l++)if(p.m>>l&1){if(d<c+w/2-1e-6)own(ST[id(x,y,l)],p.n);}if(d<c+vr-1e-6)own(SV[y*W+x],p.n);if(d<vr+.05)SV[y*W+x]=-1;}}
 auto disc=[&](double r){vector<pair<int,int>> v;int k=r/S+1;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(hypot(x,y)*S<r-1e-6)v.push_back({x,y});return v;};
 c+=.008;auto TT=disc(w+c),TV=disc(w/2+c+vr),VV=disc(2*vr+c);
 vector<int> CT(N,0),CV(N,0);vector<float> HT(N,0),HV(W*H,0);struct R{vector<int> cells;vector<int> vias;vector<vector<int>> paths;vector<int> ut,uv;};vector<R> Q(nn);
 auto use=[&](R&r){set<int> a,b;auto ad=[&](set<int>&s,int k,vector<pair<int,int>>&D,int l){int x=k%W,y=(k/W)%H;for(auto&d:D){int xx=x+d.first,yy=y+d.second;if(xx>=0&&yy>=0&&xx<W&&yy<H)s.insert(id(xx,yy,l));}};
  for(int k:r.cells){int l=k/(W*H);ad(a,k,TT,l);ad(b,k,TV,l);}for(int k:r.vias)for(int l=0;l<2;l++){ad(a,k,TV,l);ad(b,k,VV,l);}r.ut.assign(a.begin(),a.end());r.uv.assign(b.begin(),b.end());for(int k:r.ut)CT[k]++;for(int k:r.uv)CV[k]++;};
 auto rip=[&](R&r){for(int k:r.ut)CT[k]--;for(int k:r.uv)CV[k]--;r=R();};
 mt19937 g(seed);vector<int> ord(nn);iota(ord.begin(),ord.end(),0);vector<float> D(N);vector<int> F(N);double pf=.6;int best=1e9,fail=0;
 int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};int it;
 for(it=0;it<260;it++){shuffle(ord.begin(),ord.end(),g);fail=0;
  for(int n:ord){R&r=Q[n];if(it>12&&!r.cells.empty()){bool bad=false;for(int k:r.cells)if(CT[k]>1){bad=true;break;}for(int k:r.vias)if(CV[k]>1||CV[k+W*H]>1)bad=true;if(!bad)continue;}
   rip(r);vector<vector<int>> pc;for(auto&p:P)if(p.n==n){vector<int> v;for(int l=0;l<2;l++)if(p.m>>l&1)for(int y=ceil((p.y0+.1-Y0)/S);Y0+y*S<=p.y1-.1;y++)for(int x=ceil((p.x0+.1-X0)/S);X0+x*S<=p.x1-.1;x++)if(hypot(max({p.x0+p.r-X0-x*S,0.,X0+x*S-p.x1+p.r}),max({p.y0+p.r-Y0-y*S,0.,Y0+y*S-p.y1+p.r}))<=max(p.r-.1,1e-6)&&ST[id(x,y,l)]==n)v.push_back(id(x,y,l));pc.push_back(v);}
   if(pc.size()<2)continue;vector<char> tree(N,0);vector<int> tl;vector<char> done(pc.size(),0);int s0=g()%pc.size();done[s0]=1;for(int k:pc[s0])tree[k]=1,tl.push_back(k);vector<int> tgt(N,-1);for(size_t i=0;i<pc.size();i++)if(!done[i])for(int k:pc[i])tgt[k]=i;int left=pc.size()-1;
   while(left){fill(D.begin(),D.end(),1e18f);fill(F.begin(),F.end(),-1);typedef pair<float,int> Z;priority_queue<Z,vector<Z>,greater<Z>> q;for(int k:tl){D[k]=0;q.push({0,k});}int hit=-1;
    while(!q.empty()){auto[d,k]=q.top();q.pop();if(d>D[k])continue;if(tgt[k]>=0&&!done[tgt[k]]){hit=k;break;}int l=k/(W*H),x=k%W,y=(k/W)%H;
     for(int i=0;i<8;i++){int xx=x+dx[i],yy=y+dy[i];if(xx<0||yy<0||xx>=W||yy>=H)continue;int m=id(xx,yy,l);if(ST[m]!=-2&&ST[m]!=n)continue;float e=(i<4?1.f:1.414f)*(1+HT[m])*(1+pf*CT[m]);if(F[k]>=0){int pdx=x-F[k]%W,pdy=y-(F[k]/W)%H;if(pdx!=dx[i]||pdy!=dy[i])e+=.15f;}if(d+e<D[m]-1e-5){D[m]=d+e;F[m]=k;q.push({d+e,m});}}
     int v=y*W+x,o=id(x,y,1-l);if((SV[v]==-2||SV[v]==n)&&(ST[o]==-2||ST[o]==n)){float e=viac*(1+HV[v])*(1+pf*(CV[v]+CV[v+W*H]));if(d+e<D[o]-1e-5){D[o]=d+e;F[o]=k;q.push({d+e,o});}}}
    if(hit<0){fail++;break;}vector<int> path;for(int k=hit;k>=0;k=F[k])path.push_back(k);reverse(path.begin(),path.end());for(size_t i=0;i<path.size();i++){int k=path[i];if(!tree[k]){tree[k]=1;tl.push_back(k);}r.cells.push_back(k);if(i&&path[i-1]/(W*H)!=k/(W*H))r.vias.push_back(k%(W*H));}
    r.paths.push_back(path);int t=tgt[hit];done[t]=1;left--;for(int k:pc[t])if(!tree[k]){tree[k]=1;tl.push_back(k);}}
   use(r);}
  int over=0;for(auto&r:Q){for(int k:r.cells)if(CT[k]>1){over++;HT[k]+=.35f;}for(int k:r.vias)if(CV[k]>1||CV[k+W*H]>1){over++;HV[k]+=.35f;}}
  best=min(best,over);if(getenv("VERB")&&it%10==0)cerr<<it<<" over "<<over<<" fail "<<fail<<"\n";if(!over&&!fail)break;pf=min(pf*1.25,60.);}
 int over=0;double len=0;int nv=0;for(auto&r:Q){for(int k:r.cells)over+=CT[k]>1;for(int k:r.vias)over+=CV[k]>1||CV[k+W*H]>1;nv+=r.vias.size();}
 auto px=[&](int k){return X0+(k%W)*S;};auto py=[&](int k){return Y0+((k/W)%H)*S;};cout<<fixed<<setprecision(4);
 for(int n=0;n<nn;n++){set<int> vs;for(int v:Q[n].vias)if(vs.insert(v).second)cout<<"V "<<n<<" "<<px(v)<<" "<<py(v)<<"\n";for(auto&p:Q[n].paths){size_t i=0;while(i+1<p.size()){int l=p[i]/(W*H);if(p[i+1]/(W*H)!=l){i++;continue;}size_t j=i+1;int d=p[j]-p[i];while(j+1<p.size()&&p[j+1]-p[j]==d)j++;cout<<"T "<<n<<" "<<l<<" "<<px(p[i])<<" "<<py(p[i])<<" "<<px(p[j])<<" "<<py(p[j])<<"\n";len+=hypot(px(p[i])-px(p[j]),py(p[i])-py(p[j]));i=j;}}}
 cout<<"STATUS "<<over<<" "<<fail<<" "<<it<<" "<<len<<" "<<nv<<"\n";}
