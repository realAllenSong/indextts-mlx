Output assets/hero.gif
Set Shell "bash"
Set FontSize 18
Set Width 1100
Set Height 300
Set Padding 24
Set Theme "Builtin Light"
Set TypingSpeed 35ms
Hide
Type "export PATH=.venv/bin:$PATH PS1='$ ' && clear"
Enter
Show
Type "python -c 'import torch'"
Enter
Sleep 1.2s
Type "mlx-indextts generate --model models/IndexTTS-2.5-MLX --ref-audio voice.wav \"
Enter
Type "  --text '今天天气不错，我们出去走走吧。会议定在三月十五日下午两点半。' --output out.wav \"
Enter
Type "  | tail -1 | jq -c '{audio_s: .duration_s, took_s: .elapsed_s, rtf}'"
Enter
Wait+Screen@90s /"rtf":/
Sleep 3s
