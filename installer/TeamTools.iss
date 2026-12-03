; =====================================================================
; TeamTools Windows 安装包 (Inno Setup 6.x)
; =====================================================================
#define AppNameZh      "TeamTools 运维工具集"
#define AppVersion     "1.0.0"
#define AppExe         "TeamTools.exe"
#define DistDir        "D:\MyWork\MyTrae\MyTeamTools-main\backend\dist\TeamTools"

[Setup]
AppId={{F7A4E0B2-5C6D-4F12-98AB-9C5D6E7F8A1B}
AppName={#AppNameZh}
AppVersion={#AppVersion}
DefaultDirName={autopf}\TeamTools
DefaultGroupName={#AppNameZh}
OutputDir=output
OutputBaseFilename=TeamTools-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
DisableProgramGroupPage=auto
UninstallDisplayIcon={app}\{#AppExe}
; 覆盖安装时, 先把旧版本残留的前端 assets 整个删掉 ——
; 否则 StaticFiles 会把上一版没清掉的 chunk 也暴露出来,
; 浏览器可能先请求到旧 hash, 而 StaticFiles 偶发把 .js 识别成 text/plain
; Chrome 对 <script type="module"> 强制要求 JS MIME → text/plain 直接拒绝 → 白屏

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[DeleteBeforeInstall]
; 先清整个 frontend_dist 目录, 保证这次装的 dist 里没有任何旧 chunk
Name: "{app}\_internal\frontend_dist"; Flags: ifdestdir exists

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "其它图标:"; Flags: unchecked

[Files]
; Source 路径必须是反斜杠, 且 Inno 预处理会把 #define 当字面量展开
Source: "{#DistDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\{#AppNameZh}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{group}\卸载 {#AppNameZh}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppNameZh}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "立即启动 {#AppNameZh}"; Flags: nowait postinstall skipifsilent
