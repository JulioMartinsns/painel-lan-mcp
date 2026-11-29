# Painel LAN com Wireshark MCP

Atividade de Redes de Computadores. O projeto responde ao requisito mínimo:

> **Quantos dispositivos estão ativos na rede neste momento?**

Ele tem duas partes que se complementam:

1. **Painel em tempo real** (`server.py` + `dashboard.html`): varre a rede local a cada 20 segundos e mostra a contagem de dispositivos ativos, um mapa da faixa de endereços e uma tabela com IP, MAC e nome.
2. **Análise com IA** (`SKILL.md` + [Wireshark-MCP](https://github.com/bx33661/Wireshark-MCP)): uma skill que transforma a IA em analista de redes e segurança, capaz de inspecionar capturas de pacotes do Wireshark e confirmar os achados.

## Estrutura

```
.
├── README.md
├── SKILL.md           # skill: engenheiro-redes-seguranca
├── net_scan.py        # varredura da rede (ping + tabela ARP)
├── server.py          # servidor local + API em /api/devices
├── dashboard.html     # painel no navegador
└── .gitignore
```

## Como funciona o painel

1. `net_scan.py` descobre o IP do computador e assume a rede `/24` (ex.: `192.168.1.0/24`).
2. Envia um ping para cada endereço da faixa (64 em paralelo).
3. Lê a tabela ARP do sistema (`arp -a`), que também registra aparelhos que bloqueiam ping.
4. Considera ativo todo dispositivo que respondeu ao ping ou aparece na tabela ARP.
5. `server.py` repete a varredura a cada 20 segundos e `dashboard.html` consulta `/api/devices` a cada 5 segundos.

## Como rodar o painel

Requisito: Python 3.8 ou superior. Não precisa instalar nenhuma biblioteca.

```bash
python server.py
```

Abra http://localhost:8080 no navegador. A primeira varredura leva alguns segundos.

Para testar só a varredura, sem o painel:

```bash
python net_scan.py
```

## Como usar a skill com o Wireshark MCP

1. Instale o [Wireshark](https://www.wireshark.org/download.html) (inclui o `tshark`).
2. Instale e configure o servidor MCP seguindo as instruções oficiais: https://github.com/bx33661/Wireshark-MCP
3. Adicione o `SKILL.md` deste repositório à pasta de skills do seu cliente de IA.
4. Capture o tráfego por alguns minutos e salve como `captura.pcapng`:
   ```bash
   tshark -i <interface> -a duration:120 -w captura.pcapng
   ```
5. Peça à IA: *"Abra o arquivo captura.pcapng e diga quantos dispositivos únicos estão ativos na rede, com IP e MAC de cada um."*

### Conferindo o resultado manualmente

```bash
tshark -r captura.pcapng -T fields -e eth.src | sort -u
tshark -r captura.pcapng -q -z endpoints,eth
```

No Wireshark gráfico: **Estatísticas > Endpoints**, ou o filtro `arp`.

## Limitações

- Só enxerga a rede `/24` do computador onde roda.
- Um dispositivo ligado mas totalmente silencioso, que também não responde ARP, pode não aparecer.
- Entradas antigas na tabela ARP podem manter um aparelho recém-desligado na lista por alguns minutos.
- Use apenas em redes onde você tem autorização.

## Créditos

- Servidor MCP: [bx33661/Wireshark-MCP](https://github.com/bx33661/Wireshark-MCP)
- Autor: Júlio Martins