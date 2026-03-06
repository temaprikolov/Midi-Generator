Set WshShell = CreateObject("WScript.Shell")
Set oShellLink = WshShell.CreateShortcut(WshShell.SpecialFolders("Desktop") & "\MidiGenerator.lnk")
oShellLink.TargetPath = WshShell.CurrentDirectory & "\main.py"
oShellLink.WorkingDirectory = WshShell.CurrentDirectory
oShellLink.Description = "MidiGenerator by temaprikolov"
oShellLink.IconLocation = WshShell.CurrentDirectory & "\icon.ico"
oShellLink.Save()