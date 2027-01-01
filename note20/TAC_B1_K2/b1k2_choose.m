function [s,dPred,cost,raw,empty,m,ipSel,d1,x1,Ftest,M] = b1k2_choose(ref,cur,grid,vp,vn,prev,v,w,weighted,guard,carry)
%#codegen
% D2: the locked command acts now, the chosen command acts one sample later.
% This point-prediction guard is a diagnostic, not a robust safety filter.
i=reshape(cur,3,1); i=i-sum(i)/3;
e=reshape(grid,3,1); e=e-sum(e)/3;
r=reshape(ref,3,1); r=r-sum(r)/3;
old=reshape(prev,3,1);
a=pi/1000;
e1=cos(a)*e+sin(a)/sqrt(3)*[e(3)-e(2);e(1)-e(3);e(2)-e(1)];
r2=cos(2*a)*r+sin(2*a)/sqrt(3)*[r(3)-r(2);r(1)-r(3);r(2)-r(1)];
u=vp*double(old==1)-vn*double(old==-1);
x1=i+(1e-5/.01378)*(e-.1*i-(u-sum(u)/3));
d1=vp-vn-(1e-5/440e-6)*sum(i.*double(old==0));
p=(vp+vn+d1)/2; n=(vp+vn-d1)/2;
F=inf(27,1); Ftest=F; M=4*ones(27,1); Y=zeros(27,1); I=zeros(3,27);
S=zeros(3,27); legal=false(27,1); safe=false(27,1);
for j=1:27
    id=j-1;
    z=[floor(id/9);mod(floor(id/3),3);mod(id,3)]-1;
    if any(abs(z-old)>1), continue; end
    u=p*double(z==1)-n*double(z==-1);
    x=x1+(1e-5/.01378)*(e1-.1*x1-(u-sum(u)/3));
    d=d1-(1e-5/440e-6)*sum(x1.*double(z==0));
    xi=sum((x-r2).^2)/10000; yi=(d/100)^2; f=xi+v*yi;
    Ftest(j)=xi+.829516*yi;
    M(j)=sum(abs(z-old)); S(:,j)=z; Y(j)=d; I(:,j)=x;
    if weighted, f=f+w*(M(j)/6); end
    F(j)=f; legal(j)=true;
    safe(j)=(carry+M(j)<=1777 && abs(d)<=8);
end
[lo,idx]=min(F);
if ~weighted
    % lexicographic minimum (m,F,id) on F-Fmin <= epsilon
    for j=1:27
        if legal(j) && F(j)-lo<=w && (M(j)<M(idx) || (M(j)==M(idx) && F(j)<F(idx)))
            idx=j;
        end
    end
end
raw=S(:,idx); empty=~any(safe);
if guard && ~safe(idx)
    % Best surviving score. Empty sets retain raw only to keep logging failures.
    if ~empty
        temp=F; temp(~safe)=inf;
        [~,idx]=min(temp);
    end
end
s=S(:,idx); dPred=Y(idx); cost=F(idx); m=M(idx); ipSel=I(:,idx);
end
