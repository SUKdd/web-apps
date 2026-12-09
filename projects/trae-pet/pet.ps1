# -*- coding: utf-8 -*-
"""TRAE 额度桌宠：透明置顶挂件，读取 quota.json 显示额度与重置倒计时。

右键菜单：立即刷新 / 打开控制台 / 退出。左键拖动移动位置。
"""
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase

$ErrorActionPreference = 'Stop'
$Root      = Split-Path -Parent $MyInvocation.MyCommand.Path
$QuotaFile = Join-Path $Root 'quota.json'
$Python    = 'C:\Users\SKDD.I5-14600KF-SKDD\AppData\Roaming\TRAE SOLO CN\ModularData\ai-agent\vm\tools\python\python.exe'
$Libs      = Join-Path $Root 'libs'
$WarnDays  = 3
$RefreshMin = 30

$Xaml = @'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        WindowStyle="None" AllowsTransparency="True" Background="Transparent"
        Topmost="True" ShowInTaskbar="False" SizeToContent="WidthAndHeight"
        Title="TRAE 桌宠">
  <Grid Margin="10">
    <StackPanel>
      <Border x:Name="Bubble" CornerRadius="12" Background="#FFF3F9FE"
              BorderBrush="#FF9CC7E8" BorderThickness="1" Padding="12,9" Margin="0,0,0,2">
        <StackPanel>
          <TextBlock x:Name="TxtTitle" Text="TRAE 额度" FontSize="12" FontWeight="Bold" Foreground="#FF2B5F86"/>
          <TextBlock x:Name="TxtMain" Text="读取中…" FontSize="16" FontWeight="Bold"
                     Foreground="#FF1E4E6E" Margin="0,3,0,0"/>
          <TextBlock x:Name="TxtSub" Text="" FontSize="11" Foreground="#FF5A7E97" Margin="0,3,0,0"/>
        </StackPanel>
      </Border>
      <Canvas x:Name="Pet" Width="96" Height="92" HorizontalAlignment="Center">
        <Polygon Points="26,42 32,16 46,34" Fill="#FFBFE0F5" Stroke="#FF7FB4DA" StrokeThickness="1.5"/>
        <Polygon Points="70,42 64,16 50,34" Fill="#FFBFE0F5" Stroke="#FF7FB4DA" StrokeThickness="1.5"/>
        <Ellipse Canvas.Left="18" Canvas.Top="30" Width="60" Height="56"
                 Fill="#FFBFE0F5" Stroke="#FF7FB4DA" StrokeThickness="1.5"/>
        <Ellipse Canvas.Left="34" Canvas.Top="50" Width="7" Height="9" Fill="#FF2B4A5E"/>
        <Ellipse Canvas.Left="55" Canvas.Top="50" Width="7" Height="9" Fill="#FF2B4A5E"/>
        <Ellipse Canvas.Left="46" Canvas.Top="63" Width="6" Height="4" Fill="#FFE89AA8"/>
        <Path Data="M42,69 Q48,75 54,69" Stroke="#FF2B4A5E" StrokeThickness="1.5"
              StrokeStartLineCap="Round" StrokeEndLineCap="Round"/>
      </Canvas>
    </StackPanel>
  </Grid>
</Window>
'@

$win = [Windows.Markup.XamlReader]::Parse($Xaml)
$Bubble  = $win.FindName('Bubble')
$TxtMain = $win.FindName('TxtMain')
$TxtSub  = $win.FindName('TxtSub')
$Pet     = $win.FindName('Pet')

# 拖动
$win.Add_MouseLeftButtonDown({ $win.DragMove() })

function Get-Quota {
    if (-not (Test-Path $QuotaFile)) { return $null }
    try { return (Get-Content $QuotaFile -Raw -Encoding UTF8 | ConvertFrom-Json) } catch { return $null }
}

function Update-Pet {
    $q = Get-Quota
    if ($null -eq $q -or $null -eq $q.items -or $q.items.Count -eq 0) {
        $TxtMain.Text = '暂无数据'
        $TxtSub.Text  = '右键 → 立即刷新'
        $Bubble.Background   = [Windows.Media.Brushes]::White
        $Bubble.BorderBrush  = [Windows.Media.Brushes]::LightGray
        return
    }

    $first = $q.items[0]
    $TxtMain.Text = '{0} {1}' -f $first.remaining, $first.label

    $lines = @()
    if ($first.total) { $lines += ('总量 {0}' -f $first.total) }

    $days = $null
    if ($first.reset_at) {
        try {
            $reset = [datetime]::Parse($first.reset_at)
            $days  = [math]::Floor(($reset - (Get-Date)).TotalDays)
            if ($days -lt 0) { $days = 0 }
            $lines += ('距重置 {0} 天（{1}）' -f $days, $reset.ToString('MM-dd'))
        } catch { }
    }
    if ($q.items.Count -gt 1) { $lines += ('另有 {0} 项额度' -f ($q.items.Count - 1)) }
    $TxtSub.Text = ($lines -join '  ·  ')

    # 距重置 ≤ 3 天：橙色告警
    if ($null -ne $days -and $days -le $WarnDays) {
        $Bubble.Background  = [Windows.Media.Brushes]::MistyRose
        $Bubble.BorderBrush = [Windows.Media.Brushes]::Tomato
        $TxtMain.Foreground = [Windows.Media.Brushes]::Firebrick
        $TxtSub.Text = ('额度 {0} 天后重置，别浪费了！  ' -f $days) + $TxtSub.Text
    } else {
        $Bubble.Background  = [Windows.Media.Brushes]::White
        $Bubble.BorderBrush = [Windows.Media.Brushes]::LightBlue
        $TxtMain.Foreground = [Windows.Media.Brushes]::SteelBlue
    }
}

function Invoke-Fetch {
    if (-not (Test-Path $Python)) { return }
    $env:PYTHONPATH = $Libs
    Start-Process -FilePath $Python -ArgumentList ('"{0}"' -f (Join-Path $Root 'fetch_quota.py')) -WindowStyle Hidden
}

# 右键菜单
$menu = New-Object Windows.Controls.ContextMenu
foreach ($item in @(
    @{ H = '立即刷新'; A = { Invoke-Fetch } },
    @{ H = '打开控制台'; A = { Start-Process 'https://www.trae.cn/dashboard#usage' } },
    @{ H = '退出';     A = { $win.Close() } }
)) {
    $mi = New-Object Windows.Controls.MenuItem
    $mi.Header = $item.H
    $mi.Add_Click($item.A)
    $menu.Items.Add($mi) | Out-Null
}
$win.ContextMenu = $menu

# 定时器
$uiTimer = New-Object Windows.Threading.DispatcherTimer
$uiTimer.Interval = [TimeSpan]::FromSeconds(60)
$uiTimer.Add_Tick({ Update-Pet })
$uiTimer.Start()

$fetchTimer = New-Object Windows.Threading.DispatcherTimer
$fetchTimer.Interval = [TimeSpan]::FromMinutes($RefreshMin)
$fetchTimer.Add_Tick({ Invoke-Fetch })
$fetchTimer.Start()

# 上下轻微浮动
$bob = New-Object Windows.Threading.DispatcherTimer
$bob.Interval = [TimeSpan]::FromMilliseconds(120)
$step = 1
$bob.Add_Tick({
    $y = $Pet.RenderTransform.Value.OffsetY
    if ($y -gt 4) { $step = -1 } elseif ($y -lt -4) { $step = 1 }
    $Pet.RenderTransform = New-Object Windows.Media.TranslateTransform(0, ($y + $step))
})
$bob.Start()

$win.Add_Loaded({
    Update-Pet
    Invoke-Fetch
    $wa = [Windows.SystemParameters]::WorkArea
    $win.Left = $wa.Right  - $win.ActualWidth  - 24
    $win.Top  = $wa.Bottom - $win.ActualHeight - 24
})

[void]$win.ShowDialog()
