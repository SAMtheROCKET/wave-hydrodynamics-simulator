close all
clear all
clc

%=======================================
%               INPUTS
%=======================================
g = input('g = ');
rho = input('Density, rho = '); %1020;
d = input('d = enter depth (m) = ');
H = input('H = enter wave height (m) = ');
T = input('T = enter time period (s) = ');

%=======================================
%              CALCULATE
%=======================================

Lo = g*(T^2)/(2*pi);
d_by_Lo = d/Lo;
%h_by_d = h/d;
%h_by_D = h/D;
a = H/2;

syms 'L'
eqn = Lo*tanh(2*pi*d/L) == L;
L = solve(eqn,L);
L = abs(double(L));

d_by_L = d/L;
if d_by_L < 1/20
%     disp('SHALLOW WATER')
    disp = 'SHALLOW WATER'
elseif d_by_L > 1/2
%     disp('DEEP WATER')
    disp = 'DEEP WATER'
else
%     disp('INTERMEDIATE WATER')
    disp = 'INTERMEDIATE WATER'
end


sigma = (2*pi/T);
k = (2*pi/L);
C = L/T;
Co = Lo/T;
n = 0.5*(1+((2*k*d)/(sinh(2*k*d))));
CG = n*C;

% Shallow
% CG = C = sqrt(g*d);

% Deep
% CG = Co/2;

PE = g*rho*(a^2)/4; % (N/m)
KE = g*rho*(a^2)/4;
TE = g*rho*(a^2)/2;

P = n*TE*C; % (N/s)
H_by_Ho = sqrt((Co/C)/(2*n));
Ho = H/H_by_Ho;
Ks = H_by_Ho;
ao = Ho/2;
PEo = g*rho*(ao^2)/4;
KEo = g*rho*(ao^2)/4;
TEo = g*rho*(ao^2)/2;
Po = 0.5*TEo*Co;

dx = Lo/50;
dt = T/20;
x = 0:dx:Lo;
t = 0:dt:T;


%==========================================================================
%                    At any depth 'Z' from MSL
%==========================================================================
dd = d/10;
d_d = -(0:dd:d); % depth vector

for dddd = 1:length(d_d)
    z = d_d(dddd);
    D = (H/2)*(cosh(k*(d+z))/sinh(k*d)); % Semi Major Axis (Horizontal Displacement)
    B = (H/2)*(sinh(k*(d+z))/sinh(k*d)); % Semi Minor Axis (Vertical Displacement)
    
    %==========================================================================
    %                                ANIMATION
    %==========================================================================
    %=================================
    %            WAVE
    %=================================
    
    % obj = VideoWriter('wave.avi');
    % obj.Quality = 100;
    
    % obj.FrameRate = (length(t)-1)/T;
    % open(obj);
    del_x = -D:2*D/(length(t)-1):D;
    del_z = sqrt(B^2*(1-((del_x.^2)/(D^2))));
    
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%
    
    z_n(1) = del_z(end);
    x_n(1) = del_x(end);
    
    for kk = 1:length(del_z)-1
        z_n(kk+1) = -del_z(length(del_z)-kk);
        x_n(kk+1) = del_x(length(del_z)-kk);
    end
    
    z_all(dddd,:) = (d+z)+[del_z z_n];
    x_all2(dddd,:) = (L*0.5)+[del_x x_n];
    x_all1(dddd,:) = (L*0.75)+[del_x x_n];
    x_all3(dddd,:) = (L*0.25)+[del_x x_n];
end

%=======================================
%              PLOTTING
%=======================================


figure(1)
for i = 1:length(t)
    tt = t(i);

    zz = d+(0.5*H*sin(k*x-sigma*tt));
    figure(1)
    bbb = plot(x,zz,'-ob','MarkerFaceColor','b');
    hold on
%     yline(d,'-.r','M.S.L','LineWidth',2)
    msl = plot(x,d*x./x,'-.r','LineWidth',2);
    legend([msl],'M.S.L')
    
    
    
    for hh = 1:length(d_d)
%         hhh = plot(x_all(hh,:),z_all(hh,:),'b');
        hhh2 = plot(x_all2(hh,:),z_all(hh,:),'b');
        hhh1 = plot(x_all1(hh,:),z_all(hh,:),'b');
        hhh3 = plot(x_all3(hh,:),z_all(hh,:),'b');
        aaa2 = plot(x_all2(hh,2*i),z_all(hh,2*i),'or','MarkerFaceColor','r','MarkerSize',2);
        aaa1 = plot(x_all1(hh,2*i),z_all(hh,2*i),'or','MarkerFaceColor','r','MarkerSize',2);
        aaa3 = plot(x_all3(hh,2*i),z_all(hh,2*i),'or','MarkerFaceColor','r','MarkerSize',2);
    end
    delete(hhh2)
    delete(hhh1)
    delete(hhh3)
    xlabel('x (m)')
    ylabel('\eta (m)')
    xlim([x(1) x(end)]);
    ylim([0 d+H])
    title(num2str(tt,'time = %4.3f (sec)'))
    drawnow
    delete(bbb)
    hold off
    delete(aaa2)
    delete(aaa1)
    delete(aaa3)
% %     pause(0.1)
%     f = getframe(gcf);
%     writeVideo(obj,f)
end
% obj.close()
