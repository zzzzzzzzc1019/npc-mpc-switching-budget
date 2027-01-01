function [I,U,Kmin,KtoU]=b1k2_frontier(A)
% A(t,:) = [lo hi), zero-width for unexpressible actions. Fixed v, a given path.
% I(b+1) = fewest external substitutions with <= b tolerance changes, b=0:2.
% Kmin is Inf if exact reproduction by pure E3 is impossible.
% KtoU is the minimum changes when every unexpressible action is substituted.
% Continuous epsilon in [0,Inf). No rounding to a chosen mesh.
n=size(A,1); assert(n>0 && size(A,2)==2 && all(A(:,1)>=0) && all(isfinite(A(:,1))));
ok=A(:,1)<A(:,2); U=nnz(~ok);
L=0; R=inf; KtoU=0;
for t=1:n
    if ~ok(t), continue; end
    L=max(L,A(t,1)); R=min(R,A(t,2));
    if L>=R
        KtoU=KtoU+1; L=A(t,1); R=A(t,2);
    end
end
Kmin=KtoU; if U>0, Kmin=Inf; end
% A nonempty finite intersection contains its largest lower endpoint.
% Include 0 for an all-substituted block. Compress endpoint ranks only once.
[grid,~,rank]=unique([0;A(:,1);A(:,2)]);
p=numel(grid); lo=rank(2:n+1); hi=rank(n+2:end)-1;
% +Inf and upper endpoints are discarded as representatives unless also lower.
valid=false(p,1); valid(rank(1:n+1))=true;
cum=cumsum(valid); lo=cum(lo); hi=cum(max(hi,1)); p=cum(end);
I=zeros(1,3); previous=zeros(n+1,1);
mx=zeros(4*p+8,1); add=mx; floorVal=-inf(size(mx));
for b=0:2
    mx(:)=0; add(:)=0; floorVal(:)=-inf;
    now=zeros(n+1,1);
    for t=1:n
        % Either keep the last value, or start a segment after t-1.
        mx(1)=max(mx(1),previous(t)); floorVal(1)=max(floorVal(1),previous(t));
        if ok(t), raise(1,1,p,lo(t),hi(t)); end
        now(t+1)=mx(1);
    end
    previous=now; I(b+1)=n-now(end);
end
assert(all(diff(I)<=0) && all(I>=U) && all((I==U)==((0:2)>=KtoU)),'Frontier consistency error.');
    function raise(node,left,right,a,bound)
        % Lazy transform y=max(x+add,floorVal); apply +1 over [a,bound].
        if a<=left && right<=bound
            add(node)=add(node)+1;
            floorVal(node)=floorVal(node)+1;
            mx(node)=mx(node)+1;
            return
        end
        mid=floor((left+right)/2); c=2*node;
        for child=c:c+1
            mx(child)=max(mx(child)+add(node),floorVal(node));
            floorVal(child)=max(floorVal(child)+add(node),floorVal(node));
            add(child)=add(child)+add(node);
        end
        add(node)=0; floorVal(node)=-inf;
        if a<=mid, raise(c,left,mid,a,bound); end
        if bound>mid, raise(c+1,mid+1,right,a,bound); end
        mx(node)=max(mx(c),mx(c+1));
    end
end
