function folder=run_B1_K2(mode)
% RUN_B1_K2   Simulation-only tests using temporary copies of NPC_E3_D2.
% run_B1_K2('check')   4000-step reduced witness only, no Simulink
% run_B1_K2('smoke')   nominal E0 then E2
% run_B1_K2            nominal 7 arms
% run_B1_K2('stress')  14 extra arms: plant 0.7L and 1.3L, predictor nominal
% run_B1_K2('all')     nominal + stress
% run_B1_K2('long')    nominal 7 arms, 100000 scored decisions each
if nargin==0, mode="main"; end
mode=string(mode);
here=fileparts(mfilename('fullpath'));
srcDir=fullfile(fileparts(here),'NPC_D2_pair');
src=fullfile(srcDir,'NPC_E3_D2.slx');
H=4000; jobs=1:7; ratios=1;
switch mode
    case "check"
        jobs=[];
    case "smoke"
        jobs=[1 3];
    case "main"
        ratios=1;
    case "stress"
        ratios=[.7 1.3];
    case "all"
        ratios=[1 .7 1.3];
    case "long"
        H=100000;
    otherwise
        error('Use check, smoke, main, stress, all or long.');
end
startDir=pwd; origPath=path;
restorePath=onCleanup(@()path(origPath));
addpath(here,'-begin');
folder=''; reducedCheck(here);
if isempty(jobs), return; end
assert(isfile(src) && isfile(fullfile(srcDir,'E3_core.txt')), ...
    'Keep TAC_B1_K2 beside NPC_D2_pair with its original NPC_E3_D2.slx and E3_core.txt.');
srcHash=fingerprint(src);
assert(strcmpi(srcHash,'526B1A3532405EEFC2192BCE651721906F8FC9FD9FA1350C6AD3DA66F7FD1FDF'), ...
    'This model differs from the checked D2 source. Review timing before use.');
labels=["E0","E1","E2","E0_guard","E1_guard","W0","W0_guard"];
folder=fullfile(here,['results_' char(datetime('now','Format','yyyyMMdd_HHmmss_SSS'))]);
assert(~isfolder(folder)); mkdir(folder);
cache=tempname(tempdir); mkdir(cache);
prior=Simulink.fileGenControl('getConfig');
restoreSession=onCleanup(@()restoreAll(startDir,prior,cache));
cd(cache);
Simulink.fileGenControl('set','CacheFolder',fullfile(cache,'c'), ...
    'CodeGenFolder',fullfile(cache,'g'),'createDir',true);
release=version;
save(fullfile(folder,'plan.mat'),'mode','jobs','H','labels','ratios','srcHash','release');
fprintf('Results: %s\n',folder);
T=table;
for ell=ratios
    ref=[]; warm=2000;
    for j=jobs
        % E0 does not depend on the cut. Find closest GRID PHASE only.
        % This rule does not pick a favorable voltage, current or budget history.
        if j==1, last=3999+H+1; else, last=warm+H+1; end
        name=sprintf('L%03d_%s',round(100*ell),char(labels(j)));
        fprintf('Running %s (H=%d) ...\n',name,H);
        [D,elapsed]=getTrial(here,srcDir,src,j,warm,ell,last);
        if j==1
            r=2001:4000;
            ph=cos(159*pi/1000+[0 -2*pi/3 2*pi/3]);
            grid=D.e(r,:)-mean(D.e(r,:),2);
            [~,t]=min(sum((grid./vecnorm(grid,2,2)-ph/norm(ph)).^2,2));
            warm=r(t)-1;
            ref=D;
        end
        job=j; label=labels(j);
        file=fullfile(folder,[name '.mat']);
        save(file,'D','job','label','ell','warm','H','elapsed','srcHash','-v7.3');
        [row,detail]=evaluate(D,ref,j,labels(j),ell,warm,H,elapsed);
        save(file,'detail','row','-append');
        if isempty(T), T=struct2table(row); else, T=[T;struct2table(row)]; end %#ok<AGROW>
        save(fullfile(folder,'summary.mat'),'T');
        try
            writetable(T,fullfile(folder,'summary.csv'));
        catch err
            warning('B1:csv','MAT checkpoint saved. Close summary.csv. %s',err.message);
        end
        disp(T(end,{'arm','ell','K','I','empty','M','Mpost','Dmax','Rmax','ok150','sameStart','I0','I1','I2'}));
    end
end
fprintf('Completed %d trials. Use summary.csv and MAT traces in %s\n',height(T),folder);
end

function hash=fingerprint(file)
f=fopen(file,'rb'); assert(f>=0);
c=onCleanup(@()fclose(f));
md=java.security.MessageDigest.getInstance('SHA-256');
md.update(fread(f,inf,'*int8'));
hash=lower(reshape(dec2hex(typecast(md.digest(),'uint8'),2).',1,[]));
end

function reducedCheck(here)
f=fopen(fullfile(here,'k2_history.txt'),'rt'); assert(f>=0);
c=onCleanup(@()fclose(f));
hist=fscanf(f,'%d');
assert(numel(hist)==2000 && hist(end)==15);
p=[floor(hist/9) mod(floor(hist/3),3) mod(hist,3)]-1;
carry=sum(abs(diff(p)),2);
assert(all(abs(diff(p))<=1,'all') && sum(carry)==1776 && carry(1)==0);
x=[62.8048861732306;8.4737239213174;-71.278610094548];
d=-6.56661622333567; prev=p(end,:).'; H=4000;
loss=zeros(H,1); dv=loss; m=loss; ids=loss; A=zeros(H,2);
for n=1:H
    t=159+n-1;
    e=1e4*sqrt(2/3)*cos(t*pi/1000+[0;-2*pi/3;2*pi/3]);
    [v,w]=b1k2_settings(n-1,3);
    [s,dv(n),~,~,~,m(n),ip,d1,x1,F,Mv]=b1k2_choose(e/100,x,e,9000+d/2,9000-d/2,prev,v,w,false,false,0);
    A(n,:)=eligible(F,Mv,s);
    assert(A(n,1)<=w && w<A(n,2));
    if n==1
        assert(norm([x1;d1]-[68;1.8;-69.8;-7.994])<1e-9,'Initial latch mismatch.');
    end
    ir=100*sqrt(2/3)*cos((t+2)*pi/1000+[0;-2*pi/3;2*pi/3]);
    loss(n)=sum((ip-ir).^2);
    ids(n)=[9 3 1]*(s+1);
    prev=s; x=x1; d=d1;
end
M=max(win([carry;m])); N=max(win(m)); R=sqrt(max(win(loss))/6000);
assert(all(ids(1:2)==24) && M==1777 && N==1738 && max(abs(dv))<7.994001 && abs(R-1.4290906431)<1e-6, ...
    'Reduced sanity test failed. Do not launch the full model.');
md=java.security.MessageDigest.getInstance('SHA-256'); md.update(int8(ids));
key=reshape(dec2hex(typecast(md.digest(),'uint8'),2).',1,[]);
assert(strcmpi(key,'70ed3ddff6f5d59379b5b3ed07f80e187592fec6e3916c64b3ad1bd744d744ac'), ...
    'The 4000 commands differ from the Python witness.');
[I,U,Kmin]=b1k2_frontier(A);
assert(isequal(I,[2 1 0]) && U==0 && Kmin==2);
[kmid,nBlocks]=midpoint(A);
assert(kmid==7 && nBlocks==3,'Midpoint reference mismatch.');
testFrontier(A(1:100,:));
fprintf('Reduced PASS. M=%d post=%d D=%.7f R=%.9f, I=[2,1,0]. NOT a full-model result.\n',M,N,max(abs(dv)),R);
end

function [k,blocks,minWidth]=midpoint(A)
% Track a prescribed feasible target command online. This neither generates
% that target nor substitutes it for the actual model command.
width=1e-7; cap=.02; k=0; blocks=1;
L=0; R=cap; q=NaN; minWidth=cap;
for i=1:size(A,1)
    l=A(i,1); r=min(A(i,2),cap);
    if r-l<width
        k=NaN; blocks=NaN; minWidth=NaN; return;
    end
    L=max(L,l); R=min(R,r);
    if R-L<width
        L=l; R=r; blocks=blocks+1;
    end
    minWidth=min(minWidth,R-L);
    if isnan(q) || q<l || q>=r
        k=k+double(~isnan(q)); q=(L+R)/2;
    end
    assert(q>=l && q<r);
end
end

function interval=eligible(F,M,s)
% The raw action must win its own m group, including the ID tie-break.
id=1+[9 3 1]*(s(:)+1); assert(isfinite(F(id)));
group=F; group(M~=M(id))=inf; [~,winner]=min(group);
if id~=winner, interval=[0,0]; return; end
low=min(F); hi=min([inf;F(M<M(id))]);
interval=[F(id)-low hi-low];
if interval(2)<=interval(1), interval=[0,0]; end
end

function testFrontier(sample)
% Independent dense rank DP checks the lazy interval update implementation.
sets={sample,[0 1;1 inf;0 1;0 0;1 inf;0 1],[0 0;0 0],[0 inf;0 inf], ...
    [1 4;2 5;1 2;0 0;4 7;5 inf;3 6;0 2;0 1;2 5]};
for i=1:numel(sets)
    A=sets{i}; g=unique([0;A(:,1)]).'; f=zeros(3,numel(g));
    for t=1:size(A,1)
        f=max(f,[0;max(f(1:2,:),[],2)])+double(A(t,1)<=g & g<A(t,2));
    end
    assert(isequal(b1k2_frontier(A),size(A,1)-max(f,[],2).'),'DP disagreement.');
end
end

function v=win(y)
a=[0;cumsum(y(:))]; v=a(2001:end)-a(1:end-2000);
end

function [D,elapsed]=getTrial(here,srcDir,src,job,warm,ell,last)
[~,suffix]=fileparts(tempname); suffix=regexprep(suffix,'[^a-zA-Z0-9]','');
mdl=['K' suffix(end-5:end)]; assert(~bdIsLoaded(mdl) && isempty(which([mdl '.slx'])));
copyfile(src,[mdl '.slx']);
finish=onCleanup(@()closeTrial(mdl));
load_system(mdl);
rt=sfroot;
core=[mdl '/NPC_MPC_Control/NPC_MPC_Core'];
ctrl=find(rt,'-isa','Stateflow.EMChart','Path',core);
sch=find(rt,'-isa','Stateflow.EMChart','Path',[mdl '/Weight_Scheduler']);
assert(isscalar(ctrl) && isscalar(sch));
normCode=@(s)regexprep(regexprep(s,'(?m)%[^\r\n]*',''),'\s+','');
assert(strcmp(normCode(ctrl.Script),normCode(fileread(fullfile(srcDir,'E3_core.txt')))), ...
    'Unexpected E3 core. Stop.');
for n=1:3
    block=[mdl '/Inductor' num2str(n)];
    assert(strcmp(get_param(block,'l_unit'),'H') && abs(str2double(get_param(block,'l'))-.01378)<1e-12);
    if ell~=1, set_param(block,'l',sprintf('%.17g',.01378*ell)); end
    assert(abs(str2double(get_param(block,'l'))-.01378*ell)<1e-12);
end
assert(str2double(get_param([mdl '/Digital Clock'],'SampleTime'))==1e-5);
head=fileread(fullfile(here,'b1k2_core.txt'));
head=strrep(strrep(head,'B1JOB',num2str(job)),'B1WARM',num2str(warm));
settings=fileread(fullfile(here,'b1k2_settings.m'));
ctrl.Script=[head newline settings newline fileread(fullfile(here,'b1k2_choose.m'))];
sch.Script=[sprintf(['function [lambda_v,lambda_sw,Test_ID]=Weight_Scheduler(t)\n' ...
    '%%#codegen\nk=round(t(1)*1e5)-%d;\n' ...
    '[lambda_v,lambda_sw,~,~]=b1k2_settings(k,%d);\nTest_ID=%d;\nend\n'],warm,job,job) ...
    newline settings];
ports=get_param(core,'PortHandles');
taps={'kr','ki','e','up','dn','old','cmd','pred'};
for n=1:8
    if n<=6
        ph=get_param(get_param(ports.Inport(n),'Line'),'SrcPortHandle');
    else
        ph=ports.Outport(n-5);
    end
    set_param(ph,'DataLogging','on','DataLoggingNameMode','Custom','DataLoggingName',taps{n});
end
tm=tic;
out=sim(mdl,'StopTime',sprintf('%.10f',last*1e-5),'ReturnWorkspaceOutputs','on');
elapsed=toc(tm);
logs=out.logsout; logsNames=getElementNames(logs);
keys=[taps {'lambda_v','lambda_sw','iabc','iref','dv','gNPC','Vdc','Vo'}];
widths=[3 3 3 1 1 3 3 1 1 1 3 3 1 12 1 1];
D=struct('t',(0:last)'*1e-5);
for n=1:numel(keys)
    name=keys{n};
    assert(nnz(strcmp(logsNames,name))==1,'Missing/duplicate log %s',name);
    sig=logs.getElement(name).Values;
    t=double(sig.Time(:)); a=squeeze(sig.Data);
    if size(a,1)~=numel(t), a=a.'; end
    assert(isequal(size(a),[numel(t),widths(n)]),'Signal width mismatch %s.',name);
    ix=find(abs(t-round(t/1e-5)*1e-5)<1e-12);
    [k,ii]=unique(round(t(ix)/1e-5),'last');
    assert(isequal(k,(0:last)'),'Missing controller tick %s.',name);
    vals=double(a(ix(ii),:));
    assert(all(isfinite(vals),'all'),'Nonfinite log %s.',name);
    D.(name)=vals;
end
end

function [row,Z]=evaluate(A,ref,j,name,ell,warm,H,elapsed)
ix=warm+(1:H)'; y=ix+2; c=ix(1);
g=A.gNPC;
assert(all(g==0|g==1,'all') && all(g(:,1:4:end)+g(:,3:4:end)==1,'all') && ...
    all(g(:,2:4:end)+g(:,4:4:end)==1,'all') && all(g(:,1:4:end)+g(:,4:4:end)<=1,'all'));
assert(isequal(g(:,1:4:end)-g(:,4:4:end),A.old) && isequal(A.old(2:end,:),A.cmd(1:end-1,:)), ...
    'Actual gates do not follow one-tick lock. Check timing before interpreting.');
m=sum(diff(g)>0,2);
assert(isequal(m,sum(abs(A.cmd(1:end-1,:)-A.old(1:end-1,:)),2)) && ...
    all(abs(A.cmd-A.old)<=1,'all'),'Transition count mismatch.');
hist=m(c-1999:c-1);
acc=[0;cumsum(m)];
past=acc(ix)-acc(ix-1999);
K=zeros(H,2); raw=zeros(H,3); ip=raw; empty=false(H,1); latchD=zeros(H,1); latchX=raw;
intervals=zeros(H,2);
for n=1:H
    a=ix(n);
    [v,w,weighted,guard]=b1k2_settings(n-1,j);
    K(n,:)=[v w];
    assert(abs(A.lambda_v(a)-v)<1e-12 && abs(A.lambda_sw(a)-w)<1e-12,'Parameter timing mismatch.');
    [s,dp,~,r,b,~,x,d1,x1,F,Mv]=b1k2_choose(A.kr(a,:),A.ki(a,:),A.e(a,:),A.up(a),A.dn(a), ...
        A.old(a,:),v,w,weighted,guard,past(n));
    assert(isequal(s.',A.cmd(a,:)) && abs(dp-A.pred(a))<1e-7,'Policy replay mismatch at k=%d.',n-1);
    raw(n,:)=r.'; empty(n)=b; ip(n,:)=x.'; latchD(n)=d1; latchX(n,:)=x1.';
    intervals(n,:)=eligible(F,Mv,s);
    if ~weighted && ~guard
        assert(intervals(n,1)<=w && w<intervals(n,2),'Raw E3 eligibility disagreement.');
    end
end
override=any(A.cmd(ix,:)~=raw,2);
mv=win([hist;m(ix)]); post=win(m(ix));
loss=sum((A.iabc(y,:)-A.iref(y,:)).^2,2);
rv=sqrt(win(loss)/6000); dv=A.dv(y);
row=struct('arm',name,'ell',ell,'H',H,'warm',warm,'seconds',elapsed);
row.K=nnz(any(diff(K)~=0,2)); row.I=nnz(override); row.empty=nnz(empty);
[I,U,Ka,Ku]=b1k2_frontier(intervals);
row.I0=I(1); row.I1=I(2); row.I2=I(3); row.U=U; row.Kexact=Ka; row.KforU=Ku;
[row.Kmid,row.midBlocks,row.midWidth]=midpoint(intervals);
if j<=5, assert(I(row.K+1)<=row.I,'E3 witness exceeds attainable intervention count.'); end
row.M=max(mv); row.Mpost=max(post); row.Dmax=max(abs(dv)); row.Rmax=max(rv);
row.VdcMin=min(A.Vdc(y)); row.VdcMax=max(A.Vdc(y)); row.VoMin=min(A.Vo(y)); row.VoMax=max(A.Vo(y));
row.startBudget=1777-sum(hist); row.oldest=hist(1);
row.startId=(A.old(c,:)+1)*[9;3;1]; row.id0=(A.cmd(c,:)+1)*[9;3;1]; row.id1=(A.cmd(c+1,:)+1)*[9;3;1];
row.initialIerr=norm(latchX(1,:)-[68 1.8 -69.8]);
row.initialDerr=abs(latchD(1)+7.994);
row.initialGridErr=norm(A.e(c,:)-1e4*sqrt(2/3)*cos(159*pi/1000+[0 -2*pi/3 2*pi/3]));
row.predDerr=max(abs(A.pred(ix)-dv)); row.predIerr=max(vecnorm(ip-A.iabc(y,:),2,2));
row.startStateDelta=max(abs([A.ki(c,:)-ref.ki(c,:) A.kr(c,:)-ref.kr(c,:) A.e(c,:)-ref.e(c,:) ...
    A.up(c)-ref.up(c) A.dn(c)-ref.dn(c)]));
row.sameStart=isequal(A.old(1:c,:),ref.old(1:c,:)) && row.startStateDelta<1e-7;
row.initialD=abs(A.dv(c+1)); row.latchOver=nnz(abs(latchD)>8);
row.ok150=row.M<=1777 && row.Dmax<=8 && row.Rmax<=1.5;
row.ok144=row.ok150 && row.Rmax<=1.44;
row.ok300=row.M<=1777 && row.Dmax<=8 && row.Rmax<=3;
row.firstM=firstAt(mv>1777,0); row.firstD=firstAt(abs(dv)>8,0);
row.firstR150=firstAt(rv>1.5,1999); row.firstOverride=firstAt(override,0);
row.firstEmpty=firstAt(empty,0); row.firstVsE0=firstAt(any(A.cmd(ix,:)~=ref.cmd(ix,:),2),0);
row.guardFail=ismember(j,[4 5 7]) && any(empty);
row.pairedValid=row.sameStart && ~row.guardFail;
if ~row.sameStart, warning('B1:pair','Warm-up differs. Do not use this row as a matched comparison.'); end
Z=struct('k',(0:H-1)','q',K,'raw',raw,'executed',A.cmd(ix,:),'override',override, ...
    'empty',empty,'past',past,'m',m(ix),'M',mv,'D',dv,'RendIndex',(1999:H-1)', ...
    'R',rv,'iPred',ip,'latchD',latchD,'latchX',latchX,'history',hist,'E3interval',intervals);
end

function k=firstAt(test,offset)
t=find(test,1); if isempty(t), k=NaN; else, k=t-1+offset; end
end

function closeTrial(mdl)
if bdIsLoaded(mdl), close_system(mdl,0); end
end

function restoreAll(old,prior,cache)
cd(old);
Simulink.fileGenControl('setConfig','config',prior);
% Retain the private compile folder. Never clear a user or shared cache.
fprintf('Private compile cache: %s\n',cache);
end
