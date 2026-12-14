% Focused native smoke test using the unmodified pinned HOA_v2.m.
% Run from the directory containing the source/ folder.
addpath(fullfile(pwd,'source'),'-begin');
assert(strcmp(which('HOA_v2'),fullfile(pwd,'source','HOA_v2.m')));
fprintf('GNU Octave %s\n',version);
speed=6.*exp(-3.5.*abs(tan(0:50)+0.05));
fprintf('minimum radian speed = %.17g, zero modes = %d, theta11 = %.17g\n',min(speed),sum(speed==0),speed(12));
d=30; N=30; T=500; lo=-100*ones(1,d); hi=100*ones(1,d); obj=@(x)sum(x.^2);
fid=fopen('native_hoa_sphere_runs.csv','w');
fprintf(fid,'seed,d,N,generations,initial_gap,final_gap\n');
for r=1:3
  seed=20261206+r; rng(seed,'twister');
  evalc('Best=HOA_v2(obj,lo,hi,d,N,T);');
  assert(numel(Best.iteration)==T+1 && all(diff(Best.iteration)<=0));
  assert(Best.Hike==Best.iteration(end) && all(Best.Position>=lo & Best.Position<=hi));
  fprintf(fid,'%d,%d,%d,%d,%.17g,%.17g\n',seed,d,N,T,Best.iteration(1),Best.Hike);
  fprintf('seed %d initial %.17g final %.17g\n',seed,Best.iteration(1),Best.Hike);
end
fclose(fid);
