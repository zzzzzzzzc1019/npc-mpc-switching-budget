function result = npc_first_window()
% Standalone binary64 reproduction. No Simulink edits and no gate outputs.
% Run in this directory. Only the specified initial state and fixed ell.
q24 = 50331;
eps_test = q24/2^24;
ell = (70:130)'/100;
v = zeros(numel(ell),4);
for j = 1:numel(ell)
    [m,g,r,d] = oneWindow(ell(j),eps_test);
    v(j,:) = [m,g,r,d];
end
ref = readtable(fullfile(fileparts(mfilename('fullpath')),'pathbox.csv'),'VariableNamingRule','preserve');
assert(isequal(round(100*ell),ref.j));
assert(isequal(v(:,1),ref.M) && isequal(v(:,2),ref.Q) && all(v(:,3)==0));
result = table(ell,v(:,1),v(:,2),v(:,3),v(:,4),'VariableNames',{'ell','decisions','gates','fallback','peakDV'});
fprintf('Nominal M = %d; min/max M = %d/%d. Finite first-window replay only.\n',v(31,1),min(v(:,1)),max(v(:,1)));
end

function [M,G,fb,peak] = oneWindow(ell,tol)
index = (0:26)';
S = [floor(index/9),mod(floor(index/3),3),mod(index,3)]-1;
A = 9000*(S-mean(S,2));
D = (abs(S)-mean(abs(S),2))/2;
Z = double(S==0);
ph = (0:2001)'*pi/1000+[0,-2*pi/3,2*pi/3];
e = 8164.97*sin(ph);
r = (200000000/2449491)*sin(ph);
i = r(1,:); d = 0; s = 14; M = 0; fb = 0; peak = 0;
for k = 1:2000
    b = (e(k,:)-0.1*i-A(s,:)-d*D(s,:))/1378;
    i1 = i+b; d1 = d-i*Z(s,:)'/44;
    ip = i1+((e(k+1,:)-0.1*i1)-A-d1*D)/1378;
    dp = d1-Z*i1'/44;
    I = sum((ip-r(k+2,:)).^2,2);
    F = (I+3*dp.^2)/1e4;
    diffS = abs(S-S(s,:));
    move = sum(diffS,2);
    allowed = max(diffS,[],2)<=1;
    valid = allowed & I<=225 & dp.^2<=64;
    if any(valid)
        take = valid & F<=min(F(valid))+tol;
        take = take & move==min(move(take));
        val = F;
    else
        fb = fb+1; take = allowed; val = F+0.001*move/6;
    end
    val(~take) = inf;
    [~,t] = min(val);
    assert(allowed(t));
    last = move(t); M = M+last;
    i = i+b/ell; d = d1; s = t; peak = max(peak,abs(d));
end
G = M-last;
end
