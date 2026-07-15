function varargout = WPS2(varargin)
% WPS2 MATLAB code for WPS2.fig
%      WPS2, by itself, creates a new WPS2 or raises the existing
%      singleton*.
%
%      H = WPS2 returns the handle to a new WPS2 or the handle to
%      the existing singleton*.
%
%      WPS2('CALLBACK',hObject,eventData,handles,...) calls the local
%      function named CALLBACK in WPS2.M with the given input arguments.
%
%      WPS2('Property','Value',...) creates a new WPS2 or raises the
%      existing singleton*.  Starting from the left, property value pairs are
%      applied to the GUI before WPS2_OpeningFcn gets called.  An
%      unrecognized property name or invalid value makes property application
%      stop.  All inputs are passed to WPS2_OpeningFcn via varargin.
%
%      *See GUI Options on GUIDE's Tools menu.  Choose "GUI allows only one
%      instance to run (singleton)".
%
% See also: GUIDE, GUIDATA, GUIHANDLES

% Edit the above text to modify the response to help WPS2

% Last Modified by GUIDE v2.5 21-Apr-2021 03:16:46

% Begin initialization code - DO NOT EDIT
gui_Singleton = 1;
gui_State = struct('gui_Name',       mfilename, ...
                   'gui_Singleton',  gui_Singleton, ...
                   'gui_OpeningFcn', @WPS2_OpeningFcn, ...
                   'gui_OutputFcn',  @WPS2_OutputFcn, ...
                   'gui_LayoutFcn',  [] , ...
                   'gui_Callback',   []);
if nargin && ischar(varargin{1})
    gui_State.gui_Callback = str2func(varargin{1});
end

if nargout
    [varargout{1:nargout}] = gui_mainfcn(gui_State, varargin{:});
else
    gui_mainfcn(gui_State, varargin{:});
end
% End initialization code - DO NOT EDIT


% --- Executes just before WPS2 is made visible.
function WPS2_OpeningFcn(hObject, eventdata, handles, varargin)
% This function has no output args, see OutputFcn.
% hObject    handle to figure
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)
% varargin   command line arguments to WPS2 (see VARARGIN)

% Choose default command line output for WPS2
handles.output = hObject;

% Update handles structure
guidata(hObject, handles);

% UIWAIT makes WPS2 wait for user response (see UIRESUME)
% uiwait(handles.figure1);


% --- Outputs from this function are returned to the command line.
function varargout = WPS2_OutputFcn(hObject, eventdata, handles) 
% varargout  cell array for returning output args (see VARARGOUT);
% hObject    handle to figure
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Get default command line output from handles structure
varargout{1} = handles.output;



function g_tag_Callback(hObject, eventdata, handles)
% hObject    handle to g_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of g_tag as text
%        str2double(get(hObject,'String')) returns contents of g_tag as a double


% --- Executes during object creation, after setting all properties.
function g_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to g_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function rho_tag_Callback(hObject, eventdata, handles)
% hObject    handle to rho_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of rho_tag as text
%        str2double(get(hObject,'String')) returns contents of rho_tag as a double


% --- Executes during object creation, after setting all properties.
function rho_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to rho_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function d_tag_Callback(hObject, eventdata, handles)
% hObject    handle to d_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of d_tag as text
%        str2double(get(hObject,'String')) returns contents of d_tag as a double


% --- Executes during object creation, after setting all properties.
function d_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to d_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function H_tag_Callback(hObject, eventdata, handles)
% hObject    handle to H_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of H_tag as text
%        str2double(get(hObject,'String')) returns contents of H_tag as a double


% --- Executes during object creation, after setting all properties.
function H_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to H_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function T_tag_Callback(hObject, eventdata, handles)
% hObject    handle to T_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of T_tag as text
%        str2double(get(hObject,'String')) returns contents of T_tag as a double


% --- Executes during object creation, after setting all properties.
function T_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to T_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function L_tag_Callback(hObject, eventdata, handles)
% hObject    handle to L_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of L_tag as text
%        str2double(get(hObject,'String')) returns contents of L_tag as a double


% --- Executes during object creation, after setting all properties.
function L_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to L_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function Lo_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Lo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Lo_tag as text
%        str2double(get(hObject,'String')) returns contents of Lo_tag as a double


% --- Executes during object creation, after setting all properties.
function Lo_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Lo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function sigma_tag_Callback(hObject, eventdata, handles)
% hObject    handle to sigma_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of sigma_tag as text
%        str2double(get(hObject,'String')) returns contents of sigma_tag as a double


% --- Executes during object creation, after setting all properties.
function sigma_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to sigma_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function k_tag_Callback(hObject, eventdata, handles)
% hObject    handle to k_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of k_tag as text
%        str2double(get(hObject,'String')) returns contents of k_tag as a double


% --- Executes during object creation, after setting all properties.
function k_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to k_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function C_tag_Callback(hObject, eventdata, handles)
% hObject    handle to C_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of C_tag as text
%        str2double(get(hObject,'String')) returns contents of C_tag as a double


% --- Executes during object creation, after setting all properties.
function C_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to C_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function Co_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Co_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Co_tag as text
%        str2double(get(hObject,'String')) returns contents of Co_tag as a double


% --- Executes during object creation, after setting all properties.
function Co_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Co_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function n_tag_Callback(hObject, eventdata, handles)
% hObject    handle to n_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of n_tag as text
%        str2double(get(hObject,'String')) returns contents of n_tag as a double


% --- Executes during object creation, after setting all properties.
function n_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to n_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function CG_tag_Callback(hObject, eventdata, handles)
% hObject    handle to CG_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of CG_tag as text
%        str2double(get(hObject,'String')) returns contents of CG_tag as a double


% --- Executes during object creation, after setting all properties.
function CG_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to CG_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function Ho_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Ho_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Ho_tag as text
%        str2double(get(hObject,'String')) returns contents of Ho_tag as a double


% --- Executes during object creation, after setting all properties.
function Ho_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Ho_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function Ks_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Ks_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Ks_tag as text
%        str2double(get(hObject,'String')) returns contents of Ks_tag as a double


% --- Executes during object creation, after setting all properties.
function Ks_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Ks_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function PEo_tag_Callback(hObject, eventdata, handles)
% hObject    handle to PEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of PEo_tag as text
%        str2double(get(hObject,'String')) returns contents of PEo_tag as a double


% --- Executes during object creation, after setting all properties.
function PEo_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to PEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function PE_tag_Callback(hObject, eventdata, handles)
% hObject    handle to PE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of PE_tag as text
%        str2double(get(hObject,'String')) returns contents of PE_tag as a double


% --- Executes during object creation, after setting all properties.
function PE_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to PE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function KE_tag_Callback(hObject, eventdata, handles)
% hObject    handle to KE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of KE_tag as text
%        str2double(get(hObject,'String')) returns contents of KE_tag as a double


% --- Executes during object creation, after setting all properties.
function KE_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to KE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function TE_tag_Callback(hObject, eventdata, handles)
% hObject    handle to TE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of TE_tag as text
%        str2double(get(hObject,'String')) returns contents of TE_tag as a double


% --- Executes during object creation, after setting all properties.
function TE_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to TE_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function KEo_tag_Callback(hObject, eventdata, handles)
% hObject    handle to KEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of KEo_tag as text
%        str2double(get(hObject,'String')) returns contents of KEo_tag as a double


% --- Executes during object creation, after setting all properties.
function KEo_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to KEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function TEo_tag_Callback(hObject, eventdata, handles)
% hObject    handle to TEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of TEo_tag as text
%        str2double(get(hObject,'String')) returns contents of TEo_tag as a double


% --- Executes during object creation, after setting all properties.
function TEo_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to TEo_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function P_tag_Callback(hObject, eventdata, handles)
% hObject    handle to P_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of P_tag as text
%        str2double(get(hObject,'String')) returns contents of P_tag as a double


% --- Executes during object creation, after setting all properties.
function P_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to P_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end



function Po_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Po_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Po_tag as text
%        str2double(get(hObject,'String')) returns contents of Po_tag as a double


% --- Executes during object creation, after setting all properties.
function Po_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Po_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end


% --- Executes on button press in Calculate_tag.
function Calculate_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Calculate_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)
%=======================================
%               INPUTS
%=======================================
g = str2num(get(handles.g_tag,'String'));
rho = str2num(get(handles.rho_tag,'String')); %1020;
d = str2num(get(handles.d_tag,'String'));
H = str2num(get(handles.H_tag,'String'));
T = str2num(get(handles.T_tag,'String'));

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
    disp = 'SHALLOW WATER';
elseif d_by_L > 1/2
    disp = 'DEEP WATER';
else
    disp = 'INTERMEDIATE WATER';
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

    set(handles.L_tag,'String',L)
    set(handles.Lo_tag,'String',Lo)
    set(handles.sigma_tag,'String',sigma)
    set(handles.k_tag,'String',k)
    set(handles.C_tag,'String',C)
    set(handles.Co_tag,'String',Co)
    set(handles.n_tag,'String',n)
    set(handles.CG_tag,'String',CG)
    set(handles.PE_tag,'String',PE)
    set(handles.KE_tag,'String',KE)
    set(handles.TE_tag,'String',TE)
    set(handles.Ho_tag,'String',Ho)
    set(handles.Ks_tag,'String',Ks)
    set(handles.PEo_tag,'String',PEo)
    set(handles.KEo_tag,'String',KEo)
    set(handles.TEo_tag,'String',TE)
    set(handles.P_tag,'String',P)
    set(handles.Po_tag,'String',Po)
    set(handles.Case_tag,'String',disp)

    

% --- Executes on button press in Simulate_tag.
function Simulate_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Simulate_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)
%=======================================
%              PLOTTING
%=======================================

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
    
    
    del_x = -D:2*D/(length(t)-1):D;
    del_z = sqrt(B^2*(1-((del_x.^2)/(D^2))));
    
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


for i = 1:length(t)
    tt = t(i);

    zz = d+(0.5*H*sin(k*x-sigma*tt));
    axes(handles.plot_tag);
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
    
    delete(aaa2)
    delete(aaa1)
    delete(aaa3)
    hold off
end



function Case_tag_Callback(hObject, eventdata, handles)
% hObject    handle to Case_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    structure with handles and user data (see GUIDATA)

% Hints: get(hObject,'String') returns contents of Case_tag as text
%        str2double(get(hObject,'String')) returns contents of Case_tag as a double


% --- Executes during object creation, after setting all properties.
function Case_tag_CreateFcn(hObject, eventdata, handles)
% hObject    handle to Case_tag (see GCBO)
% eventdata  reserved - to be defined in a future version of MATLAB
% handles    empty - handles not created until after all CreateFcns called

% Hint: edit controls usually have a white background on Windows.
%       See ISPC and COMPUTER.
if ispc && isequal(get(hObject,'BackgroundColor'), get(0,'defaultUicontrolBackgroundColor'))
    set(hObject,'BackgroundColor','white');
end
