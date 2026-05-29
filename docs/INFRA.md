# Documentation Technique – Infrastructure Ymmo
**Projet UF B2 INFRA & DEV – Ynov Informatique**

---

## Sommaire

1. [Schéma d'architecture réseau](#1-schéma-darchitecture-réseau)
2. [Plan d'adressage IP](#2-plan-dadressage-ip)
3. [Politique de sécurité](#3-politique-de-sécurité)
4. [Plan de gestion des droits d'accès](#4-plan-de-gestion-des-droits-daccès)
5. [Guide de configuration des serveurs](#5-guide-de-configuration-des-serveurs)
6. [Plan de sauvegarde et de supervision](#6-plan-de-sauvegarde-et-de-supervision)
7. [Proposition d'une solution Cloud](#7-proposition-dune-solution-cloud)
8. [Guide de déploiement des VMs](#8-guide-de-déploiement-des-vms)
9. [Liste du matériel et budgétisation](#9-liste-du-matériel-et-budgétisation)

---

## 1. Schéma d'architecture réseau

```
                        INTERNET
                           |
                    [FAI / Opérateur]
                           |
              ┌────────────┴────────────┐
              │     SIÈGE SOCIAL        │
              │   Aix-en-Provence       │
              │                         │
              │  [Pare-feu FortiGate]   │
              │    192.168.1.1          │
              │         |               │
              │  [Switch Cisco 2960]    │
              │    /           \        │
              │ [SRV-DC1]   [SRV-WEB]  │
              │ 192.168.1.10  .20       │
              │                         │
              │  [30 postes PC]         │
              │  192.168.1.100-130      │
              │  [Imprimante] .200      │
              └────────────┬────────────┘
                           │
              ╔════════════╧════════════╗
              ║    VPN IPSec Site-à-Site ║
              ║   Tunnels chiffrés AES   ║
              ╚════════╤══════╤══════════╝
                       │      │  (x12 tunnels)
             ┌─────────┘      └──────────┐
     ┌───────┴──────┐          ┌─────────┴──────┐
     │  AGENCE 1    │          │  AGENCE 12     │
     │   Paris      │   ...    │    Lille       │
     │              │          │                │
     │ [Routeur VPN]│          │ [Routeur VPN]  │
     │ 192.168.10.1 │          │ 192.168.21.1   │
     │              │          │                │
     │ [Switch]     │          │ [Switch]       │
     │ 5 postes PC  │          │ 5 postes PC    │
     │ .100-.104    │          │ .100-.104      │
     │ Imprimante   │          │ Imprimante     │
     │ .200         │          │ .200           │
     └──────────────┘          └────────────────┘
```

### Rôle des équipements

| Équipement | Rôle |
|---|---|
| SRV-DC1 | Contrôleur de domaine Active Directory, DNS, DHCP |
| SRV-WEB | Hébergement web (Ymmo), base de données, fichiers partagés, sauvegardes |
| Pare-feu FortiGate | Filtrage entrant/sortant, NAT, terminaison VPN IPSec |
| Switch Cisco 2960 | Commutation réseau siège, VLAN |
| Routeurs agences | Terminaison VPN IPSec, DHCP local (relais vers DC1) |

---

## 2. Plan d'adressage IP

### Siège – 192.168.1.0/24

| Hôte | Adresse IP | Description |
|---|---|---|
| Pare-feu (LAN) | 192.168.1.1 | Passerelle par défaut |
| SRV-DC1 | 192.168.1.10 | AD / DNS / DHCP |
| SRV-WEB | 192.168.1.20 | Web / BDD / Fichiers |
| Postes (30) | 192.168.1.100 – .130 | DHCP dynamique |
| Imprimante | 192.168.1.200 | IP fixe |
| Broadcast | 192.168.1.255 | — |

### Agences – 192.168.X.0/24

| Agence | Réseau | Routeur | Postes | Imprimante |
|---|---|---|---|---|
| Paris | 192.168.10.0/24 | 192.168.10.1 | .100–.104 | .200 |
| Lyon | 192.168.11.0/24 | 192.168.11.1 | .100–.104 | .200 |
| Marseille | 192.168.12.0/24 | 192.168.12.1 | .100–.104 | .200 |
| Bordeaux | 192.168.13.0/24 | 192.168.13.1 | .100–.104 | .200 |
| Toulouse | 192.168.14.0/24 | 192.168.14.1 | .100–.104 | .200 |
| Nice | 192.168.15.0/24 | 192.168.15.1 | .100–.104 | .200 |
| Nantes | 192.168.16.0/24 | 192.168.16.1 | .100–.104 | .200 |
| Strasbourg | 192.168.17.0/24 | 192.168.17.1 | .100–.104 | .200 |
| Montpellier | 192.168.18.0/24 | 192.168.18.1 | .100–.104 | .200 |
| Rennes | 192.168.19.0/24 | 192.168.19.1 | .100–.104 | .200 |
| Grenoble | 192.168.20.0/24 | 192.168.20.1 | .100–.104 | .200 |
| Lille | 192.168.21.0/24 | 192.168.21.1 | .100–.104 | .200 |

### Tunnels VPN IPSec – 10.0.0.0/30

Chaque tunnel VPN utilise un sous-réseau /30 dédié :

| Tunnel | Réseau | Extrémité Siège | Extrémité Agence |
|---|---|---|---|
| Siège ↔ Paris | 10.0.0.0/30 | 10.0.0.1 | 10.0.0.2 |
| Siège ↔ Lyon | 10.0.0.4/30 | 10.0.0.5 | 10.0.0.6 |
| Siège ↔ Marseille | 10.0.0.8/30 | 10.0.0.9 | 10.0.0.10 |
| ... | ... | ... | ... |
| Siège ↔ Lille | 10.0.0.44/30 | 10.0.0.45 | 10.0.0.46 |

### DNS

| Enregistrement | Valeur |
|---|---|
| Domaine interne | ymmo.local |
| Serveur DNS primaire | 192.168.1.10 (SRV-DC1) |
| Serveur DNS secondaire | 192.168.1.20 (SRV-WEB) |
| Résolution externe | Forwarding vers 8.8.8.8 / 1.1.1.1 |

---

## 3. Politique de sécurité

### 3.1 Pare-feu – Règles de filtrage

#### Règles entrantes (WAN → LAN)

| Priorité | Source | Destination | Port | Action | Description |
|---|---|---|---|---|---|
| 1 | Tout | — | Tout | DROP | Règle par défaut (deny all) |
| 2 | Tout | SRV-WEB (IP publique) | 443 (HTTPS) | ALLOW | Site web Ymmo |
| 3 | Tout | SRV-WEB | 80 (HTTP) | REDIRECT 443 | Redirection HTTPS |
| 4 | IP agences | Pare-feu | 500, 4500 (UDP) | ALLOW | VPN IPSec |
| 5 | Admin IT | Pare-feu | 22 (SSH) | ALLOW | Administration |

#### Règles sortantes (LAN → WAN)

| Priorité | Source | Destination | Port | Action | Description |
|---|---|---|---|---|---|
| 1 | 192.168.1.0/24 | Tout | 80, 443 | ALLOW | Navigation web |
| 2 | SRV-DC1 | Tout | 53 | ALLOW | DNS externe |
| 3 | SRV-WEB | Tout | 25, 587 | ALLOW | Envoi email |
| 4 | Tout | Tout | Tout | DROP | Blocage par défaut |

#### Règles inter-sites (VPN)

| Source | Destination | Port | Action |
|---|---|---|---|
| Agences | SRV-DC1 | 389, 636 (LDAP/S) | ALLOW |
| Agences | SRV-DC1 | 88 (Kerberos) | ALLOW |
| Agences | SRV-WEB | 443 | ALLOW |
| Agences | SRV-DC1 | 53 (DNS) | ALLOW |
| Agences ↔ Agences | — | Tout | DROP |

> Les agences ne peuvent pas communiquer entre elles, uniquement avec le siège.

### 3.2 VPN IPSec – Paramètres

| Paramètre | Valeur |
|---|---|
| Mode | Tunnel (site-à-site) |
| Protocole | IKEv2 |
| Chiffrement | AES-256 |
| Authentification | SHA-256 |
| Groupe Diffie-Hellman | DH Group 14 (2048 bits) |
| Durée de vie SA | 28800 secondes (8h) |
| Authentification | Clé pré-partagée (PSK) unique par site |

### 3.3 Politique de mots de passe (GPO)

| Règle | Valeur |
|---|---|
| Longueur minimale | 12 caractères |
| Complexité | Majuscule + minuscule + chiffre + symbole |
| Historique | 10 derniers mots de passe |
| Durée de vie max | 90 jours |
| Durée de vie min | 1 jour |
| Verrouillage après | 5 tentatives échouées |
| Durée verrouillage | 30 minutes |

### 3.4 Mises à jour et antivirus

- **WSUS** installé sur SRV-WEB pour centraliser les mises à jour Windows
- Déploiement automatique des patches critiques dans les 48h
- **Windows Defender** activé sur tous les postes via GPO
- Scans planifiés toutes les nuits à 2h00

---

## 4. Plan de gestion des droits d'accès

### 4.1 Structure Active Directory

```
ymmo.local
├── OU=Siege
│   ├── OU=Direction          (Directeurs)
│   ├── OU=Informatique       (Équipe IT)
│   ├── OU=Commercial_Siege   (Commerciaux siège)
│   └── OU=Serveurs           (Comptes de service)
├── OU=Agences
│   ├── OU=Paris
│   ├── OU=Lyon
│   ├── OU=Marseille
│   ├── OU=Bordeaux
│   ├── OU=Toulouse
│   ├── OU=Nice
│   ├── OU=Nantes
│   ├── OU=Strasbourg
│   ├── OU=Montpellier
│   ├── OU=Rennes
│   ├── OU=Grenoble
│   └── OU=Lille
└── OU=Groupes_Securite
```

### 4.2 Groupes de sécurité

| Groupe | Membres | Droits |
|---|---|---|
| GRP_Admins_IT | Équipe informatique siège | Administration totale des serveurs |
| GRP_Direction | Directeurs | Accès lecture à tous les partages |
| GRP_Agents_Siege | Commerciaux siège | Accès plateforme Ymmo, partage Commercial |
| GRP_Agents_Agences | Commerciaux agences | Accès plateforme Ymmo uniquement |
| GRP_Impresssion_Siege | Tous les postes siège | Imprimante siège |
| GRP_Impression_Agence_X | Postes agence X | Imprimante agence X |

### 4.3 Matrice des droits d'accès

| Ressource | Direction | Agents Siège | Agents Agences | IT |
|---|---|---|---|---|
| Plateforme Ymmo (admin) | ✅ | ❌ | ❌ | ✅ |
| Plateforme Ymmo (agent) | ✅ | ✅ | ✅ | ✅ |
| Partage \\SRV-WEB\Commercial | Lecture | Lecture/Écriture | ❌ | Contrôle total |
| Partage \\SRV-WEB\Direction | Lecture/Écriture | ❌ | ❌ | Contrôle total |
| Partage \\SRV-WEB\Agence_X | Lecture | ❌ | Lecture/Écriture | Contrôle total |
| Imprimante siège | ✅ | ✅ | ❌ | ✅ |
| Imprimante agence X | ❌ | ❌ | ✅ (leur agence) | ✅ |
| Console serveurs | ❌ | ❌ | ❌ | ✅ |

### 4.4 GPO appliquées

| GPO | OU cible | Description |
|---|---|---|
| GPO_Securite_Mots_De_Passe | ymmo.local | Politique de mots de passe globale |
| GPO_Verrouillage_Ecran | ymmo.local | Verrouillage après 10 min d'inactivité |
| GPO_Fond_Ecran | ymmo.local | Fond d'écran Ymmo imposé |
| GPO_Blocage_USB | OU=Agences | Désactivation des ports USB (sécurité) |
| GPO_WSUS | ymmo.local | Serveur de mises à jour interne |
| GPO_Pare_Feu_Windows | ymmo.local | Activation du pare-feu Windows |
| GPO_Mappage_Lecteurs | OU=Siege | Mappage automatique des partages réseau |
| GPO_Imprimantes | Chaque OU | Déploiement automatique des imprimantes |

---

## 5. Guide de configuration des serveurs

### 5.1 SRV-DC1 – Contrôleur de domaine

**OS :** Windows Server 2022 Standard  
**IP :** 192.168.1.10 (fixe)  
**RAM :** 16 Go | **CPU :** 4 vCPU | **Stockage :** 100 Go

#### Installation Active Directory

```powershell
# 1. Définir l'IP fixe
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.1.10 -PrefixLength 24 -DefaultGateway 192.168.1.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 127.0.0.1

# 2. Renommer le serveur
Rename-Computer -NewName "SRV-DC1" -Restart

# 3. Installer les rôles AD DS et DNS
Install-WindowsFeature -Name AD-Domain-Services, DNS -IncludeManagementTools

# 4. Promouvoir en contrôleur de domaine
Install-ADDSForest `
  -DomainName "ymmo.local" `
  -DomainNetbiosName "YMMO" `
  -InstallDns:$true `
  -SafeModeAdministratorPassword (ConvertTo-SecureString "YmmoAdmin2024!" -AsPlainText -Force) `
  -Force
# Le serveur redémarre automatiquement
```

#### Configuration DHCP

```powershell
# Installer le rôle DHCP
Install-WindowsFeature -Name DHCP -IncludeManagementTools

# Autoriser le serveur DHCP dans AD
Add-DhcpServerInDC -DnsName "SRV-DC1.ymmo.local" -IPAddress 192.168.1.10

# Créer la plage pour le siège
Add-DhcpServerv4Scope -Name "Siege-Aix" `
  -StartRange 192.168.1.100 `
  -EndRange 192.168.1.130 `
  -SubnetMask 255.255.255.0 `
  -LeaseDuration "8.00:00:00"

# Options DHCP siège
Set-DhcpServerv4OptionValue -ScopeId 192.168.1.0 `
  -Router 192.168.1.1 `
  -DnsServer 192.168.1.10 `
  -DnsDomain "ymmo.local"

# Exclusions (adresses réservées)
Add-DhcpServerv4ExclusionRange -ScopeId 192.168.1.0 `
  -StartRange 192.168.1.1 `
  -EndRange 192.168.1.50
```

#### Création des OU et groupes

```powershell
# Créer les OU
New-ADOrganizationalUnit -Name "Siege"   -Path "DC=ymmo,DC=local"
New-ADOrganizationalUnit -Name "Agences" -Path "DC=ymmo,DC=local"
New-ADOrganizationalUnit -Name "Direction"       -Path "OU=Siege,DC=ymmo,DC=local"
New-ADOrganizationalUnit -Name "Informatique"    -Path "OU=Siege,DC=ymmo,DC=local"
New-ADOrganizationalUnit -Name "Commercial_Siege"-Path "OU=Siege,DC=ymmo,DC=local"

# Créer les groupes
New-ADGroup -Name "GRP_Admins_IT"      -GroupScope Global -Path "OU=Siege,DC=ymmo,DC=local"
New-ADGroup -Name "GRP_Direction"      -GroupScope Global -Path "OU=Siege,DC=ymmo,DC=local"
New-ADGroup -Name "GRP_Agents_Siege"   -GroupScope Global -Path "OU=Siege,DC=ymmo,DC=local"
New-ADGroup -Name "GRP_Agents_Agences" -GroupScope Global -Path "OU=Agences,DC=ymmo,DC=local"

# Créer un utilisateur exemple
New-ADUser -Name "Jean Dupont" `
  -GivenName "Jean" -Surname "Dupont" `
  -SamAccountName "j.dupont" `
  -UserPrincipalName "j.dupont@ymmo.local" `
  -Path "OU=Direction,OU=Siege,DC=ymmo,DC=local" `
  -AccountPassword (ConvertTo-SecureString "Ymmo2024!" -AsPlainText -Force) `
  -Enabled $true

Add-ADGroupMember -Identity "GRP_Direction" -Members "j.dupont"
```

#### Configuration DNS

```powershell
# Zone de recherche directe (créée automatiquement avec AD)
# Ajouter les enregistrements A
Add-DnsServerResourceRecordA -ZoneName "ymmo.local" -Name "SRV-DC1" -IPv4Address "192.168.1.10"
Add-DnsServerResourceRecordA -ZoneName "ymmo.local" -Name "SRV-WEB" -IPv4Address "192.168.1.20"
Add-DnsServerResourceRecordA -ZoneName "ymmo.local" -Name "www"     -IPv4Address "192.168.1.20"

# Forwarder DNS vers internet
Add-DnsServerForwarder -IPAddress "8.8.8.8","1.1.1.1"
```

---

### 5.2 SRV-WEB – Serveur applicatif

**OS :** Windows Server 2022 Standard  
**IP :** 192.168.1.20 (fixe)  
**RAM :** 32 Go | **CPU :** 8 vCPU | **Stockage :** 500 Go (SSD)

#### Rejoindre le domaine

```powershell
# Configurer l'IP
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.1.20 -PrefixLength 24 -DefaultGateway 192.168.1.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 192.168.1.10

# Renommer et rejoindre le domaine
Rename-Computer -NewName "SRV-WEB" -Restart
Add-Computer -DomainName "ymmo.local" -Credential (Get-Credential) -Restart
```

#### Installation Python et l'application Ymmo

```powershell
# 1. Installer Python 3.12 (téléchargé depuis python.org)
# Cocher "Add to PATH" lors de l'installation

# 2. Installer les dépendances
cd C:\Ymmo\backend
pip install -r requirements.txt

# 3. Initialiser la base de données
python init_db.py

# 4. Créer un service Windows pour Flask (avec NSSM)
# Télécharger NSSM depuis nssm.cc
nssm install YmmoAPI "C:\Python312\python.exe" "C:\Ymmo\backend\app.py"
nssm set YmmoAPI AppDirectory "C:\Ymmo\backend"
nssm start YmmoAPI
```

#### Partages réseau

```powershell
# Créer les dossiers partagés
New-Item -Path "C:\Partages\Commercial" -ItemType Directory
New-Item -Path "C:\Partages\Direction"  -ItemType Directory
New-Item -Path "C:\Partages\Sauvegardes" -ItemType Directory

# Créer les partages
New-SmbShare -Name "Commercial" -Path "C:\Partages\Commercial" -FullAccess "YMMO\GRP_Admins_IT" -ReadAccess "YMMO\GRP_Direction" -ChangeAccess "YMMO\GRP_Agents_Siege"
New-SmbShare -Name "Direction"  -Path "C:\Partages\Direction"  -FullAccess "YMMO\GRP_Admins_IT" -ChangeAccess "YMMO\GRP_Direction"
```

---

### 5.3 Configuration des postes agences

Lors de la jonction au domaine depuis une agence, le poste passe par le VPN :

```powershell
# Sur chaque poste agence (exemple Paris)
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.10.101 -PrefixLength 24 -DefaultGateway 192.168.10.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 192.168.1.10

# Rejoindre le domaine via VPN
Add-Computer -DomainName "ymmo.local" -OUPath "OU=Paris,OU=Agences,DC=ymmo,DC=local" -Credential (Get-Credential) -Restart
```

---

## 6. Plan de sauvegarde et de supervision

### 6.1 Stratégie de sauvegarde (3-2-1)

> **Règle 3-2-1** : 3 copies des données, sur 2 supports différents, dont 1 hors site.

| Copie | Support | Emplacement |
|---|---|---|
| Copie 1 | Disque local SRV-WEB | \\SRV-WEB\Sauvegardes |
| Copie 2 | NAS dédié | Siège (réseau isolé) |
| Copie 3 | Cloud Azure Blob | Hors site (Microsoft France) |

### 6.2 Planning des sauvegardes

| Type | Fréquence | Heure | Rétention | Cible |
|---|---|---|---|---|
| Sauvegarde complète | Hebdomadaire (dimanche) | 02h00 | 4 semaines | NAS + Azure |
| Sauvegarde incrémentale | Quotidienne (lun-sam) | 23h00 | 7 jours | NAS |
| Snapshot base de données | Toutes les 6h | 00/06/12/18h | 48h | Disque local |
| Sauvegarde AD (état système) | Quotidienne | 01h00 | 30 jours | NAS |

```powershell
# Planifier la sauvegarde complète hebdomadaire avec Windows Server Backup
$Policy = New-WBPolicy
$BackupTarget = New-WBBackupTarget -NetworkPath "\\NAS\Sauvegardes\SRV-WEB" -Credential (Get-Credential)
Add-WBBackupTarget -Policy $Policy -Target $BackupTarget
Add-WBVolume -Policy $Policy -Volume (Get-WBVolume -AllVolumes)
Set-WBSchedule -Policy $Policy -Schedule 02:00
Set-WBPolicy -Policy $Policy
```

### 6.3 Supervision (monitoring)

#### Outils utilisés

| Outil | Usage |
|---|---|
| Windows Admin Center | Surveillance CPU, RAM, disque des serveurs |
| Event Viewer | Journaux Windows (erreurs, connexions) |
| Pare-feu logs | Trafic réseau suspect |
| PRTG Network Monitor (gratuit 100 capteurs) | Ping, bande passante, état VPN |

#### Alertes configurées

| Alerte | Seuil | Notification |
|---|---|---|
| CPU SRV-WEB > 85% | 5 min | Email admin |
| RAM SRV-WEB > 90% | — | Email admin |
| Espace disque < 20% | — | Email admin |
| VPN agence down | 2 min | Email + SMS admin |
| 5 échecs connexion AD | — | Email admin (alerte sécurité) |
| Service YmmoAPI arrêté | 1 min | Email admin |

---

## 7. Proposition d'une solution Cloud

### 7.1 Architecture hybride recommandée

Pour Ymmo, nous proposons une architecture **hybride** : infrastructure locale existante + services Cloud Microsoft Azure.

```
    Infrastructure on-premise (Siège)
    ┌─────────────────────────────┐
    │  SRV-DC1  │  SRV-WEB       │
    │  (AD/DNS) │  (App/BDD)     │
    └─────┬─────────────┬─────────┘
          │             │ Azure ExpressRoute / VPN Gateway
    ┌─────▼─────────────▼─────────┐
    │         Microsoft Azure     │
    │  ┌──────────┐ ┌──────────┐  │
    │  │ Azure AD │ │ Azure    │  │
    │  │ (sync)   │ │ Backup   │  │
    │  └──────────┘ └──────────┘  │
    │  ┌──────────┐ ┌──────────┐  │
    │  │ Azure    │ │ Azure    │  │
    │  │ Monitor  │ │ Blob     │  │
    │  └──────────┘ └──────────┘  │
    └─────────────────────────────┘
```

### 7.2 Services Azure utilisés

| Service | Usage | Coût estimé/mois |
|---|---|---|
| Azure AD Connect | Synchronisation AD local ↔ Azure AD | Gratuit |
| Azure Backup | Sauvegarde hors site (règle 3-2-1) | ~30 €/mois |
| Azure Blob Storage | Stockage des sauvegardes (LRS) | ~15 €/mois |
| Azure Monitor | Supervision centralisée | ~20 €/mois |
| Azure VPN Gateway | Connexion site-à-site sécurisée | ~100 €/mois |

**Total Cloud :** ~165 €/mois

### 7.3 Avantages

- Sauvegardes hors site automatiques (conformité 3-2-1)
- Supervision centralisée sans serveur dédié
- Identité unifiée pour les accès mobiles (Microsoft 365)
- Scalabilité en cas d'ouverture de nouvelles agences

---

## 8. Guide de déploiement des VMs

> **Pour la démonstration**, 3 VMs suffisent selon le brief.

### 8.1 Logiciels requis

- **VirtualBox** (gratuit) ou VMware Workstation
- **Windows Server 2022 Evaluation** (gratuit 180 jours – microsoft.com)
- **Windows 11** ou Windows 10 (licence étudiant ou évaluation)
- **pfSense CE** (gratuit – pfsense.org)

### 8.2 Configuration des VMs

| VM | OS | RAM | CPU | Disque | IP |
|---|---|---|---|---|---|
| VM-RTR | pfSense CE | 1 Go | 1 | 10 Go | WAN: DHCP / LAN: 192.168.1.1 |
| VM-SRV | Windows Server 2022 | 4 Go | 2 | 60 Go | 192.168.1.10 |
| VM-CLIENT | Windows 11 | 4 Go | 2 | 50 Go | DHCP (192.168.1.100) |

**Réseau VirtualBox :** Créer un réseau interne « ymmo-lan » + 1 adaptateur NAT sur VM-RTR.

---

### 8.3 Étape 1 – Installer pfSense (VM-RTR)

1. Créer la VM avec **2 cartes réseau** :
   - Carte 1 : **NAT** (accès internet)
   - Carte 2 : **Réseau interne** « ymmo-lan »

2. Démarrer sur l'ISO pfSense → accepter toutes les options par défaut.

3. Au premier démarrage, assigner les interfaces :
   ```
   WAN → em0 (NAT)
   LAN → em1 (ymmo-lan) → IP : 192.168.1.1/24
   ```

4. Accéder à l'interface web depuis VM-CLIENT : `http://192.168.1.1`
   - Login : `admin` / `pfsense`

5. Dans **Firewall > Rules > LAN** : autoriser tout le trafic LAN (pour la démo).

6. Dans **VPN > IPSec** : configurer un tunnel vers une agence simulée (optionnel pour la démo).

---

### 8.4 Étape 2 – Installer Windows Server (VM-SRV)

1. Créer la VM avec **1 carte réseau** sur « ymmo-lan ».

2. Installer **Windows Server 2022 avec interface graphique**.

3. Après installation, exécuter les commandes PowerShell de la [section 5.1](#51-srv-dc1--contrôleur-de-domaine) dans l'ordre.

4. Vérifier depuis VM-SRV :
   ```powershell
   Get-ADDomain              # Doit afficher ymmo.local
   Get-DhcpServerv4Scope     # Doit afficher la plage 192.168.1.100-130
   Resolve-DnsName ymmo.local # Doit répondre
   ```

---

### 8.5 Étape 3 – Configurer le poste client (VM-CLIENT)

1. Créer la VM sur « ymmo-lan », démarrer Windows 11.

2. Vérifier que le DHCP a attribué une IP :
   ```
   ipconfig /all
   → IP : 192.168.1.100
   → DNS : 192.168.1.10
   → Passerelle : 192.168.1.1
   ```

3. Joindre le domaine :
   - Paramètres > Système > Informations système > Changer les paramètres
   - Domaine : `ymmo.local`
   - Identifiants : Administrateur du domaine

4. Redémarrer et se connecter avec un compte AD (ex. `j.dupont@ymmo.local`).

5. Vérifier les GPO appliquées :
   ```cmd
   gpresult /r
   ```

---

### 8.6 Vérifications finales

```powershell
# Depuis VM-SRV – Lister les ordinateurs du domaine
Get-ADComputer -Filter *

# Lister les utilisateurs
Get-ADUser -Filter * | Select Name, SamAccountName

# Vérifier le DHCP
Get-DhcpServerv4Lease -ScopeId 192.168.1.0

# Tester la résolution DNS
Resolve-DnsName SRV-WEB.ymmo.local
```

```cmd
# Depuis VM-CLIENT – Tester la connectivité
ping 192.168.1.1       :: Pare-feu
ping 192.168.1.10      :: SRV-DC1
ping 192.168.1.20      :: SRV-WEB
nslookup ymmo.local    :: DNS
```

---

## 9. Liste du matériel et budgétisation

### 9.1 Siège social (Aix-en-Provence)

| Quantité | Matériel | Prix unitaire HT | Total HT |
|---|---|---|---|
| 2 | Serveur Dell PowerEdge R350 (32 Go RAM, 2x 1 To SSD) | 3 500 € | 7 000 € |
| 1 | Pare-feu Fortinet FortiGate 60F | 800 € | 800 € |
| 1 | Switch Cisco Catalyst 2960-24TT | 1 200 € | 1 200 € |
| 1 | NAS Synology DS923+ (4x 4 To) | 1 100 € | 1 100 € |
| 1 | Onduleur APC Smart-UPS 1500VA | 600 € | 600 € |
| 30 | PC HP EliteDesk 800 G9 (16 Go, SSD 256 Go) | 900 € | 27 000 € |
| 30 | Écran HP 24" Full HD | 180 € | 5 400 € |
| 1 | Imprimante HP LaserJet Enterprise M507dn | 700 € | 700 € |
| 5 | Câbles réseau Cat6 (lot 10m) | 20 € | 100 € |
| **TOTAL SIÈGE** | | | **43 900 €** |

### 9.2 Agences (× 12)

| Quantité | Matériel | Prix unitaire HT | Total HT (×12) |
|---|---|---|---|
| 1 | Routeur VPN Cisco RV340 | 400 € | 4 800 € |
| 1 | Switch TP-Link TL-SG108 (8 ports) | 40 € | 480 € |
| 5 | PC HP EliteDesk 600 G9 (8 Go, SSD 256 Go) | 700 € | 42 000 € |
| 5 | Écran HP 22" HD | 130 € | 7 800 € |
| 1 | Imprimante HP LaserJet M110w | 200 € | 2 400 € |
| **TOTAL AGENCES** | | | **57 480 €** |

### 9.3 Licences logicielles

| Logiciel | Quantité | Prix HT | Total HT |
|---|---|---|---|
| Windows Server 2022 Standard | 2 | 900 € | 1 800 € |
| CAL Windows Server (utilisateur) | 100 | 35 € | 3 500 € |
| Microsoft 365 Business Standard | 90 | 12,50 €/mois | 1 125 €/mois |
| Windows 11 Pro | 90 | 150 € | 13 500 € |
| **TOTAL LICENCES (hors abonnement)** | | | **18 800 €** |
| **Abonnement mensuel M365** | | | **1 125 €/mois** |

### 9.4 Services Cloud (Azure)

| Service | Coût mensuel estimé |
|---|---|
| Azure Backup | 30 € |
| Azure Blob Storage | 15 € |
| Azure Monitor | 20 € |
| Azure VPN Gateway | 100 € |
| **Total Cloud/mois** | **165 €** |

### 9.5 Récapitulatif budget

| Poste | Coût HT |
|---|---|
| Matériel siège | 43 900 € |
| Matériel agences (×12) | 57 480 € |
| Licences (achat unique) | 18 800 € |
| **Total investissement initial** | **120 180 €** |
| Abonnements mensuels (M365 + Azure) | **1 290 €/mois** |
| **Coût annuel (abonnements)** | **15 480 €** |

> **TVA (20%) à ajouter** : investissement initial → **144 216 € TTC**

---

*Documentation réalisée dans le cadre du Bachelor 2 Ynov Informatique – Projet UF INFRA & DEV 2025/2026*
