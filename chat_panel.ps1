[xml]$layout = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'queen.xaml')
$chat = [Windows.Markup.XamlReader]::Load([Xml.XmlNodeReader]::new($layout))
foreach ($id in 'Portrait','StatusLine','Messages','HistoryView','InputBox','SendBtn','ClearChat','Choice','Hint') {
    Set-Variable -Name $id -Value $chat.FindName($id) -Scope Script
}
$script:turns = @()
$script:worker = $null
$timer = [Windows.Threading.DispatcherTimer]::new()
$timer.Interval = [TimeSpan]::FromMilliseconds(150)

function Add-Bubble($text, $mine=$false) {
    $box = [Windows.Controls.TextBox]::new()
    $box.IsReadOnly = $true
    $box.BorderThickness = 0
    $box.TextWrapping = 'Wrap'
    $box.Foreground = 'White'
    $box.Background = if ($mine) { '#5A40A7' } else { '#282540' }
    $box.HorizontalAlignment = if ($mine) { 'Right' } else { 'Left' }
    $box.MaxWidth = [Math]::Max(225,$chat.ActualWidth - 92)
    $box.Margin = '0,4,0,5'
    $box.Padding = '12,9,12,9'
    $box.Text = $text
    [void]$Messages.Children.Add($box)
    $HistoryView.ScrollToEnd()
}
function Reset-Chat {
    $script:turns = @()
    $Messages.Children.Clear()
    $StatusLine.Text = 'Ready'
    $Portrait.Source = $frames.Hello
    $Hint.Text = if ($Choice.SelectedIndex -eq 0) { 'Qwen on this PC. Changing mode clears chat.' }
        else { 'Sends messages and recent context to Gemini. Usage may cost money.' }
    Add-Bubble "Hi Rocky! Ask me a question or paste a sentence to rewrite."
}
function Set-Busy($busy) {
    $SendBtn.IsEnabled = $Choice.IsEnabled = $ClearChat.IsEnabled = !$busy
    $InputBox.IsReadOnly = $busy
    $StatusLine.Text = if ($busy) { 'Thinking...' } else { 'Ready' }
}
function Finish-Chat($answer) {
    $timer.Stop()
    Set-Busy $false
    if ($answer) {
        $script:turns = @(($script:turns + @{question=$InputBox.Text;answer=$answer}) | Select-Object -Last 4)
        $InputBox.Clear()
        Add-Bubble $answer
        Set-QueenPose 'Happy'
    } else {
        $StatusLine.Text = 'No reply'
        Add-Bubble 'Could not get a reply. Check Ollama for Local, or your Gemini settings for Cloud. Your message is ready to retry.'
        Set-QueenPose 'Teary'
    }
    $Portrait.Source = $avatar.Source
    if ($chat.IsActive) { [void]$InputBox.Focus() }
}
function Send-Chat {
    if (!$SendBtn.IsEnabled -or !$InputBox.Text.Trim()) { return }
    Add-Bubble $InputBox.Text $true
    Set-Busy $true
    Set-QueenPose 'Thinking'
    $Portrait.Source = $frames.Thinking
    try {
        $payload = @{mode=$Choice.SelectedItem.Content.ToString().ToLowerInvariant();text=$InputBox.Text;history=$script:turns} | ConvertTo-Json -Compress -Depth 5
        $info = [Diagnostics.ProcessStartInfo]::new()
        $info.FileName = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
        $info.WorkingDirectory = $PSScriptRoot
        $info.Arguments = '-u queen_chat.py'
        $info.CreateNoWindow = $true
        $info.UseShellExecute = $false
        $info.RedirectStandardInput = $true
        $info.RedirectStandardOutput = $true
        $script:worker = [Diagnostics.Process]::Start($info)
        $script:reply = $worker.StandardOutput.ReadToEndAsync()
        $bytes = [Text.Encoding]::UTF8.GetBytes($payload)
        $worker.StandardInput.BaseStream.Write($bytes,0,$bytes.Length)
        $worker.StandardInput.Close()
        $script:deadline = [DateTime]::UtcNow.AddSeconds(150)
        $timer.Start()
    } catch { Finish-Chat $null }
}
function Poll-Chat {
    if ($reply.IsCompleted) {
        try { $data = ConvertFrom-Json -InputObject $reply.Result } catch { $data = $null }
        Finish-Chat $data.reply
    } elseif ([DateTime]::UtcNow -gt $deadline) {
        if (!$worker.HasExited) { $worker.Kill() }
        Finish-Chat $null
    }
}
function Show-Chat {
    if (!$chat.Owner) { $chat.Owner=$window }
    $chat.Left = [Math]::Max($area.Left,[Math]::Min($window.Left-$chat.Width-8,$area.Right-$chat.Width))
    $chat.Top = [Math]::Max($area.Top,[Math]::Min($window.Top+$window.Height-$chat.Height,$area.Bottom-$chat.Height))
    $chat.Show()
    [void]$chat.Activate()
    [void]$InputBox.Focus()
}
$timer.Add_Tick({ Poll-Chat })
$ClearChat.Add_Click({ Reset-Chat })
$Choice.Add_SelectionChanged({ Reset-Chat })
$SendBtn.Add_Click({ Send-Chat })
$InputBox.Add_PreviewKeyDown({
    param($sender,$event)
    if ($event.Key -eq 'Return' -and [Windows.Input.Keyboard]::Modifiers -eq 'None') {
        $event.Handled=$true
        Send-Chat
    }
})
$chat.Add_Closing({param($sender,$event) if (!$script:leaving) { $event.Cancel=$true; $chat.Hide() }})
$chat.Add_KeyDown({param($sender,$event) if ($event.Key -eq 'Escape') { $chat.Hide() }})
$window.Add_Closing({
    $script:leaving=$true
    $timer.Stop()
    if ($worker -and !$worker.HasExited) { $worker.Kill() }
})
Reset-Chat
