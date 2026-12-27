param([switch]$SelfTest, [switch]$ChatTest, [switch]$OpenChat)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase
$source = [Windows.Media.Imaging.BitmapImage]::new([Uri](Join-Path $PSScriptRoot 'assets\queen.png'))
$poses = @('Hello','Blink','Happy','Teary','Thinking','Sleepy')
$frames = @{}
for ($i=0; $i -lt 6; $i++) {
    $x = 512 * ($i % 3)
    $y = 512 * [Math]::Floor($i / 3)
    $rect = [Windows.Int32Rect]::new($x+68,$y,395,506)
    $frames[$poses[$i]] = [Windows.Media.Imaging.CroppedBitmap]::new($source,$rect)
}

$window = [Windows.Window]::new()
$window.Title = 'VOID Queen'
$window.WindowStyle = 'None'
$window.ResizeMode = 'NoResize'
$window.AllowsTransparency = $true
$window.Background = [Windows.Media.Brushes]::Transparent
$window.Topmost = $true
$window.ShowActivated = $false
$window.Width = 158
$window.Height = 222
$area = [Windows.SystemParameters]::WorkArea
$window.Left = $area.Right - $window.Width - 32
$window.Top = $area.Bottom - $window.Height - 32

$avatar = [Windows.Controls.Image]::new()
$avatar.Height = 200
$avatar.ToolTip = 'VOID Queen   |   Click to chat   |   Drag to move   |   Right-click for options'
[Windows.Media.RenderOptions]::SetBitmapScalingMode($avatar,'HighQuality')
$window.Content = $avatar
$offset = [Windows.Media.TranslateTransform]::new()
$avatar.RenderTransform = $offset
$float = [Windows.Media.Animation.DoubleAnimation]::new()
$float.From = -5
$float.To = 5
$float.Duration = [Windows.Duration]::new([TimeSpan]::FromSeconds(1.6))
$float.AutoReverse = $true
$float.RepeatBehavior = [Windows.Media.Animation.RepeatBehavior]::Forever
$float.EasingFunction = [Windows.Media.Animation.SineEase]::new()
$float.EasingFunction.EasingMode = 'EaseInOut'
$offset.BeginAnimation([Windows.Media.TranslateTransform]::YProperty,$float)

$blink = [Windows.Threading.DispatcherTimer]::new()
function Set-QueenPose([string]$name) {
    $blink.Stop()
    $script:pose = $name
    $avatar.Source = $frames[$name]
    if ($name -eq 'Hello') {
        $blink.Interval = [TimeSpan]::FromSeconds(4)
        $blink.Start()
    }
}
$blink.Add_Tick({
    if ($avatar.Source -eq $frames.Hello) {
        $avatar.Source = $frames.Blink
        $blink.Interval = [TimeSpan]::FromMilliseconds(180)
    } else { Set-QueenPose 'Hello' }
})
Set-QueenPose 'Hello'
$menu = [Windows.Controls.ContextMenu]::new()
foreach ($name in $poses) {
    $entry = [Windows.Controls.MenuItem]::new()
    $entry.Header = $name
    $entry.Add_Click({param($sender,$event) Set-QueenPose $sender.Header})
    [void]$menu.Items.Add($entry)
}
[void]$menu.Items.Add([Windows.Controls.Separator]::new())
$pin = [Windows.Controls.MenuItem]::new()
$pin.Header = 'Always on top'
$pin.IsCheckable = $true
$pin.IsChecked = $true
$pin.Add_Click({$window.Topmost = $pin.IsChecked})
[void]$menu.Items.Add($pin)
$quit = [Windows.Controls.MenuItem]::new()
$quit.Header = 'Exit Queen'
$quit.Add_Click({$window.Close()})
[void]$menu.Items.Add($quit)
$avatar.ContextMenu = $menu
$avatar.Add_MouseLeftButtonDown({
    $left = $window.Left
    $top = $window.Top
    $window.DragMove()
    if ([Math]::Abs($window.Left-$left) + [Math]::Abs($window.Top-$top) -lt 4) {
        Show-Chat
    }
})
$window.Add_KeyDown({param($sender,$event) if ($event.Key -eq 'Escape') { $window.Close() }})
$window.Add_Closed({ $blink.Stop() })
. (Join-Path $PSScriptRoot 'chat_panel.ps1')
if ($OpenChat) { $window.Add_ContentRendered({ if (!$script:opened) { $script:opened=$true; Show-Chat } }) }
if ($ChatTest) {
    $InputBox.Text='Reply with just the word READY.'
    Send-Chat
    while ($timer.IsEnabled) { Start-Sleep -Milliseconds 150; Poll-Chat }
    if (!$turns.Count) { throw 'Local chat failed' }
    Write-Output $turns[0].answer
    $Choice.SelectedIndex=1
    if ($turns.Count) { throw 'History was not reset' }
    $window.Close()
} elseif ($SelfTest) {
    foreach ($name in $poses) {
        Set-QueenPose $name
        if ($avatar.Source.PixelWidth -ne 395 -or $avatar.Source -ne $frames[$name]) { throw $name }
    }
    $window.Show()
    Show-Chat
    if (!$chat.IsVisible -or !$SendBtn.IsEnabled) { throw 'Chat is not ready' }
    Write-Output "Visible: $($chat.Title) at $($chat.Left),$($chat.Top)"
    $window.Close()
    Write-Output 'All six expressions loaded.'
} else {
    [void]$window.ShowDialog()
}
