; Instalador de Mis Tareas. Subir Version en cada entrega. No cambiar AppId: sirve para actualizar encima.
; /DPrueba crea uno aparte, que no toca la app ni las tareas reales.
#define Version "1.6.1"
#ifdef Prueba
  #define Nombre "Mis tareas (prueba)"
  #define Id "MisTareasPrueba"
  #define Mutex "bod.MisTareas.Prueba"
  #define Salida "Instalar PRUEBA"
#else
  #define Nombre "Mis tareas"
  #define Id "MisTareas"
  #define Mutex "bod.MisTareas"
  #define Salida "Instalar Mis Tareas"
#endif

[Setup]
AppId={#Id}
AppName={#Nombre}
AppVersion={#Version}
AppPublisher=bod
AppPublisherURL=https://bodmotion.netlify.app
AppCopyright=Copyright (c) 2026 bod. Licencia MIT
VersionInfoVersion={#Version}
LicenseFile=..\app\LICENCIA.txt
AppMutex={#Mutex}
; Junto al instalador, no en C. Al actualizar se usa la carpeta de la vez anterior.
DefaultDirName={src}\programa
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
DisableDirPage=no
AppendDefaultDirName=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\app\cuy.ico
UninstallDisplayIcon={app}\cuy.ico
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
OutputDir=..
OutputBaseFilename={#Salida}

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "inicio"; Description: "Abrir Mis tareas al prender el PC (así el atajo de anotar siempre sirve)"

[Files]
Source: "..\app\*"; DestDir: "{app}"; Excludes: "__pycache__,tareas*.json,\datos,\herramientas\whisper\*.bin,\herramientas\whisper\*.wav"; Flags: ignoreversion recursesubdirs
Source: "..\app\herramientas\whisper\*.bin"; DestDir: "{app}\herramientas\whisper"; Flags: ignoreversion nocompression

[Icons]
Name: "{userprograms}\{#Nombre}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\recordatorio.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\cuy.ico"; AppUserModelID: "{#Mutex}"
Name: "{userdesktop}\{#Nombre}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\recordatorio.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\cuy.ico"; AppUserModelID: "{#Mutex}"

Name: "{userstartup}\{#Nombre}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\recordatorio.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\cuy.ico"; AppUserModelID: "{#Mutex}"; Tasks: inicio

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\recordatorio.pyw"""; WorkingDir: "{app}"; Description: "Abrir Mis tareas"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\python"

[Code]
{ La primera vez, copia las tareas de la version vieja: su carpeta sale del acceso directo que ya habia.
  Si ya hay tareas en la carpeta datos no las toca. Al desinstalar, las tareas se quedan. }
procedure TraerTareas;
var
  Datos, Lnk, Arg, Vieja: String;
  Shell, Acceso: Variant;
  P: Integer;
begin
  Datos := ExpandConstant('{app}\datos');
  Lnk := ExpandConstant('{userprograms}\Mis tareas.lnk');
  if FileExists(Datos + '\tareas.json') or not FileExists(Lnk) then exit;
  try
    Shell := CreateOleObject('WScript.Shell');
    Acceso := Shell.CreateShortcut(Lnk);
    Arg := Acceso.Arguments;
  except
    exit;
  end;
  P := Pos('"', Arg);
  if P = 0 then exit;
  Delete(Arg, 1, P);
  P := Pos('"', Arg);
  if P = 0 then exit;
  Vieja := ExtractFileDir(Copy(Arg, 1, P - 1));
  if FileExists(Vieja + '\datos\tareas.json') then Vieja := Vieja + '\datos';
  if not FileExists(Vieja + '\tareas.json') then exit;
  ForceDirectories(Datos);
  if not CopyFile(Vieja + '\tareas.json', Datos + '\tareas.json', True) then
    RaiseException('No se pudieron copiar tus tareas desde ' + Vieja);
  CopyFile(Vieja + '\tareas.vista.json', Datos + '\tareas.vista.json', True);
  CopyFile(Vieja + '\tareas.descargas.json', Datos + '\tareas.descargas.json', True);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then TraerTareas;
end;
