# SPDX-License-Identifier: GPL-3.0-or-later
# Crée Todo96.lnk (à épingler dans la barre des tâches) avec l'AppUserModelID
# "AZ96.Todo96", identique à celui posé par l'app au démarrage : l'icône épinglée
# passe alors en état "ouvert" quand l'app tourne, sans doublon.
param(
    [string]$ExePath = "$PSScriptRoot\dist\Todo96.exe",
    [string]$LnkPath = "$PSScriptRoot\dist\Todo96.lnk",
    [string]$Aumid  = "AZ96.Todo96"
)

$dir = Split-Path -Parent $ExePath

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class Lnk {
    [StructLayout(LayoutKind.Sequential, Pack = 4)]
    public struct PROPERTYKEY { public Guid fmtid; public uint pid; }

    [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99")]
    public interface IPropertyStore {
        uint GetCount();
        PROPERTYKEY GetAt(uint iProp);
        object GetValue(ref PROPERTYKEY key);
        void SetValue(ref PROPERTYKEY key, object pv);
        void Commit();
    }

    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = true)]
    static extern int SHGetPropertyStoreFromParsingName(
        string pszPath, IntPtr pbc, uint grfMode, ref Guid riid, out IntPtr ppv);

    public static void SetAumid(string lnkPath, string aumid) {
        var key = new PROPERTYKEY {
            fmtid = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5D3"), pid = 5
        };
        var iid = new Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99");
        IntPtr ppv;
        const uint STGM_READWRITE = 0x00000002;
        int hr = SHGetPropertyStoreFromParsingName(lnkPath, IntPtr.Zero, STGM_READWRITE, ref iid, out ppv);
        if (hr != 0 || ppv == IntPtr.Zero) throw new Exception("SHGetPropertyStoreFromParsingName HRESULT " + hr.ToString("X8"));
        try {
            var ps = (IPropertyStore)Marshal.GetObjectForIUnknown(ppv);
            ps.SetValue(ref key, aumid);
            ps.Commit();
        } finally {
            Marshal.Release(ppv);
        }
    }
}
'@ -ErrorAction Stop

$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut($LnkPath)
$sc.TargetPath = $ExePath
$sc.WorkingDirectory = $dir
$sc.IconLocation = "$ExePath,0"
$sc.Description = "Todo96 - liste de tâches libre (GNU GPLv3)"
$sc.Save()

[Lnk]::SetAumid($LnkPath, $Aumid)
Write-Output "Raccourci créé : $LnkPath (AUMID=$Aumid)"
