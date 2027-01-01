function [v,w,weighted,guard] = b1k2_settings(k,job)
%#codegen
% k=0 is the first evaluated decision. The shared warm-up uses E0.
v=.829516; w=.0014; weighted=false; guard=false;
if k>=0
    weighted=(job==6 || job==7);
    guard=(job==4 || job==5 || job==7);
    if weighted
        v=1; w=.0063;
    elseif (job==2 || job==3 || job==5) && k==0
        w=.0048;
    elseif job==3 && k==1
        w=.0125;
    end
end
end
