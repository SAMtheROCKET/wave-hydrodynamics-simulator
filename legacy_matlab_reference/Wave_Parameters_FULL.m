close all
clear all
clc

g = 9.81; rho = 1020;

d = input('d = enter depth (m) = ');
H = input('H = enter wave height (m) = ');
T = input('T = enter time period (s) = ');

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


% fprintf('L = %6.4f (m) \n',L)
% fprintf('d/Lo = %6.4f \n',d_by_Lo)
% fprintf('d/L = %6.4f \n',d_by_L)
% fprintf('k = %6.4f (1/m) \n',k)
% fprintf('sigma = %6.4f (rad/s) \n',sigma)
% fprintf('n = %6.4f \n',n)
% fprintf('KE = %6.4f (N/m) \n',KE)
% fprintf('PE = %6.4f (N/m) \n',PE)
% fprintf('TE = %6.4f (N/m) \n',TE)
% fprintf('P = %6.4f (N/s) (Power) \n \n',P)
% 
% fprintf('KEo = %6.4f (N/m) \n',KEo)
% fprintf('PEo = %6.4f (N/m) \n',PEo)
% fprintf('TEo = %6.4f (N/m) \n',TEo)
% fprintf('Po = %6.4f (N/s) (Power) \n \n',Po)

%==========================================================================
%                    At MSL (@ Sea Surface) Z = 0
%==========================================================================

% % z = 0, from SWL (@ Sea Surface)
% u_bar1 = (pi*H/L)*(C/2)*((cosh(2*k*(d)))/((sinh(k*d))^2)); % Mass Transport Velocity
% u_max1 = (pi*H/T)*((cosh(k*(d)))/(sinh(k*d)));
% w_max1 = -(pi*H/T)*((sinh(k*(d)))/(sinh(k*d)));
% u_dot_max1 = -(2*(pi^2)*H/(T^2))*((cosh(k*(d)))/(sinh(k*d)));
% w_dot_max1 = -(2*(pi^2)*H/(T^2))*((sinh(k*(d)))/(sinh(k*d)));
% 
% D1 = (H/2)*(cosh(k*(d))/sinh(k*d)); % Semi Major Axis (Horizontal Displacement)
% B1 = (H/2)*(sinh(k*(d))/sinh(k*d)); % Semi Minor Axis (Vertical Displacement)

% fprintf('At Sea Surface @ z = 0 (m) :- \n')
% fprintf('D = %6.4f (m) = Semi-Major Axis (Horizontal Displacement) \n',D1)
% fprintf('B = %6.4f (m) = Semi-Minor Axis (Vertical Displacement) \n',B1)
% fprintf('u_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Velocity \n',u_max1)
% fprintf('w_max = %6.4f (m/s) = Max. Vertical Water Particle Velocity \n',w_max1)
% fprintf('u_dot_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Acceleration \n',u_dot_max1)
% fprintf('w_dot_max = %6.4f (m/s) = Vertical Water Particle Acceleration \n',w_dot_max1)
% fprintf('u_bar = %6.4f (m/s) = Mass Trasport Velocity (Horizontal Displacement) \n \n \n',...
%     u_bar1)


%==========================================================================
%                    At any depth 'Z' from MSL
%==========================================================================
% z = input('z = water depth from MSL (m) = ');
% fprintf('z = -(%6.4f) :- \n',z); % z = 0; from SWL
% u_bar = (pi*H/L)*(C/2)*((cosh(2*k*(d+z)))/((sinh(k*d))^2)); % Mass Transport Velocity
% % u = (pi*H/T)*(cosh(k*(d+z)))*(sin(-sigma*t))/(sinh(k*d));
% % w = (-pi*H/T)*(sinh(k*(d+z)))*(cos(-sigma*t))/(sinh(k*d));
% 
% u_max = (pi*H/T)*((cosh(k*(d+z)))/(sinh(k*d)));
% w_max = -(pi*H/T)*((sinh(k*(d+z)))/(sinh(k*d)));
% u_dot_max = -(2*(pi^2)*H/(T^2))*((cosh(k*(d+z)))/(sinh(k*d)));
% w_dot_max = -(2*(pi^2)*H/(T^2))*((sinh(k*(d+z)))/(sinh(k*d)));
% 
% D = (H/2)*(cosh(k*(d+z))/sinh(k*d)); % Semi Major Axis (Horizontal Displacement)
% B = (H/2)*(sinh(k*(d+z))/sinh(k*d)); % Semi Minor Axis (Vertical Displacement)
% 
% fprintf('from MSL @ z = %6.4f (m) \n',z)
% fprintf('D = %6.4f (m) = Semi-Major Axis (Horizontal Displacement) \n',D)
% fprintf('B = %6.4f (m) = Semi-Minor Axis (Vertical Displacement) \n',B)
% fprintf('u_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Velocity \n',u_max)
% fprintf('w_max = %6.4f (m/s) = Max. Vertical Water Particle Velocity \n',w_max)
% fprintf('u_dot_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Acceleration \n',u_dot_max)
% fprintf('w_dot_max = %6.4f (m/s) = Vertical Water Particle Acceleration \n',w_dot_max)
% fprintf('u_bar = %6.4f (m/s) = Mass Trasport Velocity (Horizontal Displacement) \n \n \n',...
%     u_bar)


%==========================================================================
%                        At Sea-Bed @ Z = -d 
%==========================================================================
% % z = -d; from SWL
% u_bar2 = (pi*H/L)*(C/2)*((cosh(2*k*(d-d)))/((sinh(k*d))^2)); % Mass Transport Velocity
% u_max2 = (pi*H/T)*((cosh(k*(d-d)))/(sinh(k*d)));
% w_max2 = -(pi*H/T)*((sinh(k*(d-d)))/(sinh(k*d)));
% u_dot_max2 = -(2*(pi^2)*H/(T^2))*((cosh(k*(d-d)))/(sinh(k*d)));
% w_dot_max2 = -(2*(pi^2)*H/(T^2))*((sinh(k*(d-d)))/(sinh(k*d)));
% 
% D2 = (H/2)*(cosh(k*(d-d))/sinh(k*d)); % Semi Major Axis (Horizontal Displacement)
% B2 = (H/2)*(sinh(k*(d-d))/sinh(k*d)); % Semi Minor Axis (Vertical Displacement)
% 
% fprintf(' At Sea-Bed @ z = -d (m) :- \n')
% fprintf('D = %6.4f (m) = Semi-Major Axis (Horizontal Displacement) \n',D2)
% fprintf('B = %6.4f (m) = Semi-Minor Axis (Vertical Displacement) \n',B2)
% fprintf('u_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Velocity \n',u_max2)
% fprintf('w_max = Max. Vertical Water Particle Velocity = %6.4f (m/s) \n',w_max2)
% fprintf('u_dot_max = %6.4f (m/s) = Max. Horizontal Water Particle (Orbital) Acceleration \n',u_dot_max2)
% fprintf('w_dot_max = %6.4f (m/s) = Vertical Water Particle Acceleration \n',w_dot_max2)
% fprintf('u_bar = %6.4f (m/s) = Mass Trasport Velocity (Horizontal Displacement) \n \n \n',...
%     u_bar2)


%==========================================================================
%                                ANIMATION
%==========================================================================
%=================================
%            WAVE
%=================================

dx = Lo/50;
dt = T/20;
x = 0:dx:Lo;
t = 0:dt:T;

obj = VideoWriter('wave.avi');
obj.Quality = 100;
% obj.FrameRate = 2;
obj.FrameRate = (length(t)-1)/T;
open(obj);
figure(1)
for i = 1:length(t)
    tt = t(i);
    z = 0.5*H*sin(k*x-sigma*tt);
    plot(x,z,'-ob','MarkerFaceColor','b')
    yline(0,'-.r','M.S.L','LineWidth',2)
    xlabel('x (m)')
    ylabel('\eta (m)')
    axis([x(1) x(end) -H*2/3 H*2/3])
    title(num2str(tt,'time = %4.3f (sec)'))
%     colormap jet
%     colorbar
    drawnow
%     pause(0.1)
    f = getframe(gcf);
    writeVideo(obj,f)
end
obj.close()

