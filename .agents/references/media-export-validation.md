# Validação técnica da exportação

Usar após o patch de teste, antes de juntar segmentos e na entrega final. Complementa a inspeção editorial/visual de [edit-review-protocol.md](edit-review-protocol.md); não a substitui.

## Ferramenta reutilizável

Da raiz do workspace, com FFmpeg/FFprobe locais:

```powershell
python .agents/skills/media-quality-assurance/scripts/check-export.py caminho/master.mp4 --fps 30 --decode --report caminho/qa-export.json
```

Em revisão **apenas visual** que preserva o áudio aprovado, acrescentar `--reference-audio caminho/master-anterior.mp4`. O hash compara os pacotes AAC, não uma interpretação da fala. Não exigir hashes iguais quando a tarefa pede cortes ou processamento de áudio.

Antes de concatenar, usar `--segment caminho/parte-a.mp4 --segment caminho/parte-b.mp4` para comparar extradata dos streams. Partes precisam também de limites/keyframes corretos. Parâmetros incompatíveis bloqueiam stream copy; perfis iguais por nome não garantem SPS/PPS iguais.

- O script não altera a mídia, executa os processos sequencialmente e limita threads. Em Windows, monitora RAM livre (padrão: pelo menos 25%) e RAM do subprocesso (padrão: até 1024 MiB); ambos podem ser definidos pelo plano. Fora de Windows, o relatório identifica que esse watchdog não está disponível.
- A análise de headers percorre o bitstream inteiro. A análise de tempos aceita a reordenação normal de PTS de B frames, mas verifica a cadência de apresentação e DTS crescente. Não carrega frames completos na RAM.
- Sem `--decode`, a ferramenta faz apenas as verificações rápidas. Não registrar decode completo como executado. `passed` significa que os checks técnicos solicitados passaram, não aprovação audiovisual final.
- Ao alterar essa ferramenta, validar as regressões pequenas e sequenciais com `python .agents/skills/media-quality-assurance/scripts/test_check_export.py`: arquivo uniforme, mistura interna de perfis apesar do header inicial Baseline, quadro ausente e headers incompatíveis para concat. Os testes usam mídia sintética temporária, não os vídeos pessoais.

## Bloqueios que devem ser resolvidos

1. Vídeo H.264 de entrega sem yuv420p/8 bits ou alternando Baseline/Main/High/High 4:4:4 ao longo do arquivo. Um perfil uniforme Baseline/Main/High pode ser adequado conforme o preset; **Baseline 4.1 foi a correção de Yotsuba, não uma regra para toda resolução/FPS**.
2. Mudanças não planejadas de nível, cor, chroma, profundidade, SAR, dimensões ou timestamps entre segmentos. Configurar `format=yuv420p` **depois do último** xfade/overlay, não apenas antes dele. Uniformizar também os metadados de cor por frame no fim do grafo quando herdados de intermediários.
3. Falhas de cadência: lacunas, quadros com timestamps duplicados ou DTS inválido. Usar CFR de saída explícito; o filtro `fps` pode ser reinicializado quando o input muda de formato e sozinho deixar lacunas.
4. Áudio ausente ou discrepância A/V não explicada maior que um quadro. A tolerância não autoriza mover só um stream para “zerar” um atraso original.
5. Decode integral com erro. Usar `-xerror` para não aceitar silenciosamente corrupção tolerada pelo decoder.

## Evidências complementares obrigatórias

- Fonte/saída, preset, FPS, perfil, pixel format, cor, duração e comandos no relatório.
- Inspecionar frames reais e janelas curtas atravessando as transições. Contato estável no meio do card não prova ausência de flick na borda.
- Conferir começo, fim, emendas de fala, última palavra e respiro. Medir/escutar o áudio conforme os recursos disponíveis; anotar o que não foi ouvido.
- Validar SRT/VTT na timeline final, incluindo texto, não apenas ordem/limites dos cues. Conferir thumbnail completa e 320×180 contra a área preta real.
- Se for possível testar no player do usuário, registrar o resultado. Caso contrário, escrever “não testado diretamente”; sucesso no FFmpeg não equivale a teste no Media Player do Windows.
- Reusar evidências de conteúdo idêntico quando comprovado. Não renderizar nem repetir todos os testes de um projeto sem alteração relevante, falha ou dúvida concreta.
