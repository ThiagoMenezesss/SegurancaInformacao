# Entrega 4 — Auditoria e Correção de Vulnerabilidades (Ambiente Windows)

**Vídeo de Demonstração:** [https://drive.google.com/file/d/1CL95ZXqT5q9zDK7DPQ3U_kQrYm0s3lXC/view?usp=drivesdk]

## 1. Objetivo e Escopo
Auditoria de segurança (SAST e SCA) e remediação de vulnerabilidades em uma aplicação web Python projetada para servidores **Windows (Windows Server 2022 / Windows 11)**. O escopo cobre revisão de dependências, gestão de segredos, autenticação, criptografia, exposição de rede e retestes automatizados.

## 2. Arquivos
- `app_vulneravel.py`: Código-fonte inicial auditado (com falhas intencionais).
- `app_corrigido.py`: Código-fonte remediado conforme OWASP Top 10, ASVS e ISO/IEC 27002.
- `requirements_vulneravel.txt`: Dependências iniciais com CVEs conhecidos.
- `requirements_corrigido.txt`: Dependências atualizadas e auditadas.
- `.env.example`: Modelo de variáveis de ambiente do Windows.

## 3. Execução no Windows PowerShell

### Instalação das ferramentas
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install bandit pip-audit flask werkzeug

### Auditoria Inicial (Antes)
    bandit -r .\app_vulneravel.py
    pip-audit -r .\requirements_vulneravel.txt

### Configuração de Ambiente e Reteste (Depois)
    $env:APP_SECRET_KEY = "9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c"
    $env:ADMIN_INIT_PASSWORD = "SenhaForte@Auditoria2026!"
    bandit -r .\app_corrigido.py
    pip-audit -r .\requirements_corrigido.txt
    python .\app_corrigido.py

## 4. Matriz de Achados e Correções

| ID | Achado | Risco | Referência | Correção | Reteste |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **AUD-01** | Segredos *hardcoded* (`CWE-798`) | **Crítico** | OWASP A07 / ASVS V2.10 / ISO 27002 8.24 | Variáveis de ambiente (`os.environ`) | **Corrigido** |
| **AUD-02** | Hash MD5 sem *salt* (`CWE-328`) | **Alto** | OWASP A02 / ASVS V2.4.1 / NIST PR.DS-1 | `PBKDF2-HMAC-SHA256` (600k iterações) | **Corrigido** |
| **AUD-03** | SQL Injection no login (`CWE-89`) | **Crítico** | OWASP A03 / ASVS V5.3.4 / ISO 27002 8.28 | Consultas SQL parametrizadas (`?`) | **Corrigido** |
| **AUD-04** | Bind `0.0.0.0` e `debug=True` (`CWE-489`) | **Alto** | OWASP A05 / ASVS V14.2.1 / NIST PR.AC-5 | Bind em `127.0.0.1` e `debug=False` | **Corrigido** |
| **AUD-05** | Dependências com CVEs (`Flask`, `PyJWT`, `Requests`) | **Alto** | OWASP A06 / ASVS V14.2.3 / ISO 27002 8.8 | Atualização para versões estáveis | **Corrigido** |