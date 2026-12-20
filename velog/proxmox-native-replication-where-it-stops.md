*Proxmox 복제의 현재 상태, 그리고 AI 시대의 DR에 아직 준비되지 않은 이유*

복제는 재해 복구(DR)의 출발점입니다. 복제가 RPO, 즉 호스트나 사이트 장애, 랜섬웨어 공격으로 VM과 컨테이너를 잃었을 때 얼마만큼의 작업을 잃는지를 결정합니다. Proxmox VE에는 VM과 컨테이너를 다른 곳으로 복사하는 네이티브 방법이 여러 가지 있습니다. 하지만 그중 어느 것도 DR을 위해 만들어지지 않았고, 2026년 지금 그 차이는 그 어느 때보다 중요합니다.

## 2026년, 기준이 바뀌었다

공격은 더 이상 사람의 속도로 움직이지 않습니다.

- Unit 42는 AI 에이전트가 정찰, 침투, 내부 확산을 맡아 기업 네트워크 침투를 **10시간 이내**에 끝낸 사건을 조사했습니다. 사람으로 이루어진 팀이라면 약 **2주**가 걸리는 일입니다([The Register](https://www.theregister.com/security/2026/09/02/ai-agents-carried-out-every-step-of-this-ransomware-attack-then-left-the-victim-an-80-page-security-audit/5294009)).
- 2026년 7월, JADEPUFFER로 알려진 랜섬웨어 공격이 **처음부터 끝까지 AI 모델에 의해** 실행된 것으로 밝혀졌습니다([DSCI 위협 보고서](https://www.dsci.in/files/content/advisory/2026/threat-report-september-26.pdf)).
- Sophos의 2026년 조사에서 랜섬웨어 공격의 **79%가** **탈취된 계정**에서 시작되었습니다([Sophos](https://www.sophos.com/en-us/press/press-releases/2026/07/79-percent-ransomware-attacks-originate-from-compromised-identities)). 또한 백업이 침해된 피해자는 몸값을 지불하는 비율이 훨씬 높아 **67% 대 36%였습니다**([Sophos, Backup Drill 경유](https://backupdrill.com/research/backup-restore-failure-statistics)).

따라서 이제 DR 사본은 네 가지를 해내야 합니다. 운영 환경보다 몇 초만 뒤처질 것, 공격 *이전*의 시점을 보관할 것, VM 안의 공격자가 닿을 수 없는 곳에 있을 것, 업무를 멈추지 않고 테스트할 수 있을 것. Proxmox의 각 방법이 이를 얼마나 충족하는지 살펴보겠습니다.

## Proxmox는 스토리지 계층에서 복제한다

![Proxmox VE 네이티브 복제 방법](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-native-options-ko.png)

### ZFS 스토리지 복제

Proxmox VE 기본 복제(`pvesr`)는 "게스트 볼륨을 다른 노드로 복제하여 공유 스토리지 없이도 모든 데이터를 사용할 수 있게 하는" 기능입니다([Proxmox VE 문서](https://pve.proxmox.com/pve-docs/chapter-pvesr.html)). 문서에 명시된 목적은 로컬 스토리지 위 게스트의 이중화와 마이그레이션 시간 단축입니다.

- **ZFS 전용.** 문서에 나열된 스토리지 유형은 로컬 ZFS 하나뿐입니다.
- **최선이어도 1분.** 최소 복제 간격은 1분이며, 새 작업의 기본값은 15분마다입니다([Proxmox 위키](https://pve.proxmox.com/wiki/Storage_Replication)).
- **데이터 손실은 전제.** 위키에는 마지막 동기화부터 노드 장애 시점까지 데이터 손실이 생길 수 있다고 분명히 적혀 있습니다.

2026년 11월 25일에 출시된 Proxmox VE 9.3에는 복제 중 게스트 파일 시스템 동결을 건너뛰는 옵션이 추가되었습니다. ZFS 이외로 복제를 확장하는 것은 여전히 로드맵 항목입니다([Proxmox VE 로드맵](https://pve.proxmox.com/wiki/Roadmap)).

### Ceph RBD 미러링

양쪽 사이트 모두 Ceph를 운영한다면, RBD 미러링으로 블록 장치를 클러스터 간에 저널 모드 또는 스냅샷 모드로 복제할 수 있습니다([Proxmox 위키](https://pve.proxmox.com/wiki/Ceph_RBD_Mirroring)).

- **명령줄 전용.** 사용자, 키링, 풀 피어링, `rbd-mirror` 데몬을 양쪽 클러스터에서 모두 수동으로 구성합니다.
- **페일오버는 수동.** 두 번째 사이트에서 이미지를 직접 승격하고, VM과 컨테이너 설정 파일도 직접 복사해야 합니다.
- **저널 모드에는 대가가 있다.** 모든 쓰기가 데이터와 저널 양쪽에 들어갑니다. 대상이 따라가지 못하면 저널 객체가 원본 클러스터를 가득 채울 수 있습니다. 컨테이너에는 KRBD가 필요한데 KRBD는 저널 미러링을 지원하지 않으므로 스냅샷 모드를 써야 합니다.

### Proxmox Backup Server

PBS는 백업이지 복제가 아닙니다. 동기화 작업은 일정에 따라 데이터스토어를 다른 PBS로 보내거나 다른 PBS에서 가져옵니다([PBS 문서](https://pbs.proxmox.com/docs/managing-remotes.html)). VM을 되살리려면 리스토어가 필요하고, RPO는 곧 백업 일정입니다.

### Proxmox Datacenter Manager

Datacenter Manager 1.0(2025년 12월)은 클러스터 간 라이브 마이그레이션을 추가했습니다([Proxmox](https://proxmox.com/en/about/company-details/press-releases/proxmox-datacenter-manager-1-0)). 라이브 마이그레이션은 양쪽 사이트가 모두 살아 있어야 하므로 계획된 유지보수에는 도움이 되지만 재해에는 도움이 되지 않습니다. 최신 버전인 1.2(2026년 12월 2일)에도 복제나 DR 기능은 없습니다. 데이터센터 장애 시 수동 복구를 위한 오프사이트 복제는 날짜 없는 개발 방향으로 로드맵에 올라 있을 뿐입니다([PDM 로드맵](https://pdm.proxmox.com/roadmap.html)).

## 어디서 멈추는가

**스토리지.** VM이 LVM thin, LVM thick, iSCSI나 FC LUN, 디렉터리 스토리지, NFS 위에 있다면 Proxmox에는 기본 복제 기능이 전혀 없습니다. 많은 운영 클러스터가 바로 그곳에 있습니다.

**시간.** 복제본은 마지막 동기화 시점만큼만 최신이고, 복사한 데이터만큼만 깨끗합니다. 랜섬웨어가 디스크를 암호화하면 다음 동기화가 암호화된 블록을 그대로 복사합니다. 그때 필요한 것은 암호화가 시작되기 전의 시점인데, 복제만으로는 고를 수 있는 시간축이 없습니다.

![복제본은 공격도 복사한다. 복구 지점은 그렇지 않다.](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-replica-vs-recovery-point-ko.png)

**테스트.** Arcserve 조사에 따르면 조직의 **24.1%가** 전체 복구를 한 번도 테스트한 적이 없습니다([StorageNewsletter](https://www.storagenewsletter.com/2026/06/10/arcserve-report-65-of-organizations-overestimate-ransomware-recovery-readiness/)). 테스트할 때마다 복제를 멈추거나 하나뿐인 정상 사본을 승격해야 한다면, 아무도 테스트하지 않습니다.

## 오케스트레이션은 DR의 절반이고, 네이티브 도구는 페일백에서 무너진다

블록 복사는 쉬운 절반입니다. 페일오버는 일련의 절차입니다. 올바른 VM과 컨테이너를 올바른 순서로 띄우고, DR 사이트에서 올바른 주소를 부여하고, 제대로 동작하는지 확인하고, 나중에 떠나 있는 동안 바뀐 것을 잃지 않고 모두 원래 자리로 되돌리는 것. 이 흐름이 오케스트레이션이며, Proxmox는 이를 제공하지 않습니다.

![복제는 한 단계일 뿐. 나머지는 오케스트레이션.](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-orchestration-ko.png)

Blockbridge는 2026년 VMware의 DR 기능을 Proxmox 네이티브 도구와 대응시켜 정리했고([Blockbridge 기술 노트](https://kb.blockbridge.com/technote/proxmox-vmware-disaster-recovery/)), 다음을 지적했습니다.

- **복구 계획이 없다.** Proxmox에는 복구 계획을 담는 기능이 없습니다. 런북은 플랫폼 밖의 스크립트와 문서에 있습니다.
- DR 사이트의 **부팅 순서 제어가 없고**, 두 번째 클러스터로 **게스트 설정을 복사하는 기능도 없다**.
- **주소 변경이 없다.** 미리 준비하지 않은 게스트는 수동으로 새 IP 주소를 설정해야 합니다.
- **테스트 모드가 없다.** 리허설은 격리된 네트워크에 직접 복제하거나 리스토어하는 것을 뜻합니다.
- **사이트 간 페일백이 없다.** 복제 방향을 게스트마다 수동으로 뒤집어야 합니다.

가장 아픈 곳은 페일백입니다. 팀이 지쳐 있고 원래 사이트가 막 돌아온 시점에 해야 하기 때문입니다.

- **ZFS 복제와 HA.** 장애 노드가 클러스터에 다시 들어오면 오래된 볼륨이 남아 있어 원래 노드로 돌아가는 이동이 실패할 수 있습니다. 2026년 포럼 보고에서는 페일백이 "volume ... already exists"로 실패하며 10초마다 재시도를 반복했고, Proxmox 직원은 장애 노드의 볼륨을 수동으로 삭제하라고 안내했습니다([Proxmox 포럼](https://forum.proxmox.com/threads/vm-failback-with-cloudinit-and-zfs-replication-fails.181516/)). 같은 패턴은 복제 기능이 처음 나왔을 때부터 보고되었고([pve-devel, 2017년](https://pve.proxmox.com/pipermail/pve-devel/2017-November/029583.html)), 흔한 해결책은 볼륨 삭제와 작업 수동 편집입니다.
- **Ceph RBD 미러링.** 계획되지 않은 페일오버 후에도 이전 프라이머리는 자신이 여전히 이미지의 주인이라고 여기기 때문에, 돌아갈 때마다 스플릿 브레인과 처음부터의 재동기화를 거치게 됩니다([Proxmox 포럼](https://forum.proxmox.com/posts/865222/)). 사이트 간 회선으로 모든 디스크를 통째로 다시 복사한다는 뜻입니다. Proxmox 위키 절차를 따른 한 사용자는 페일백 후 DR 사이트에서 했던 변경이 모두 사라졌다고 보고했습니다([Proxmox 포럼](https://forum.proxmox.com/threads/im-struggle-with-failback-in-ceph-rbd-mirror.187141/)).

DR 제품의 가치는 바로 여기서 나옵니다. 순서, 주소, 복구 지점을 아는 하나의 계획. 운영 환경을 건드리지 않고 평일 오후에 돌릴 수 있는 테스트. 그리고 모든 것을 순서대로 원래 자리로 돌려놓는 페일백입니다.

## 한눈에 비교

| | ZFS 복제 | Ceph RBD 미러링 | PBS 동기화 | KVMDR |
|---|---|---|---|---|
| 스토리지 | 로컬 ZFS 전용 | 양쪽 사이트에 Ceph | 모두 가능(백업) | 호스트에서 동작, 스토리지 위에서 보호 |
| 최선의 RPO | 1분 간격 | 모드와 회선에 따라 다름 | 백업 일정 | 몇 초(준동기) |
| 공격 이전 시점으로 복구 | 불가, 마지막 동기화만 | 불가, 마지막 미러 상태만 | 백업 시점만 | 가능, 모든 복구 지점 |
| 페일오버 | 복제본 노드에서 HA 재시작 | 수동 승격과 설정 복사 | 리스토어 | 원클릭 |
| 페일백 | HA 페일오버 후 수동 정리 | 스플릿 브레인과 전체 재동기화 | 다시 리스토어 | 가능, 단계적으로 원본 복귀 |
| 복구 계획 | 없음 | 없음 | 없음 | 있음, 부팅 순서가 있는 그룹 |
| 부팅 순서와 Re-IP | 없음 | 없음 | 없음 | 있음 |
| DR 사이트의 VM·컨테이너 설정 | 클러스터 안에서 공유 | 수동 복사 | 백업 안에 있음 | 있음 |
| 운영 중단 없는 DR 테스트 | 없음 | 없음 | 수동 리스토어 | 있음, 시뮬레이션 VM |
| 컨테이너(LXC) | 지원 | 스냅샷 모드만 | 지원(백업) | 지원, Proxmox VE 간 |

## KVMDR: 완전한 DR 운영, 그리고 획기적으로 줄어든 RPO와 RTO

KVMDR은 디스크를 복사하는 또 하나의 방법이 아닙니다. Proxmox VE, oVirt, OLVM을 위한 완전한 DR 운영으로, 위 그림의 모든 단계를 하나의 제품에서 VM과 컨테이너 모두에 제공합니다.

**RPO를 획기적으로: 분이 아니라 초.** KVMDR은 하이퍼바이저 호스트에서 모든 변경을 준동기로 복제하며, 게스트 안에는 아무것도 설치하지 않습니다. 네이티브 복제는 최선이어도 1분, 기본값으로는 15분을 기다립니다. KVMDR은 몇 초 간격으로 복구 지점을 유지하므로, 잃는 것은 일정 한 번 분량의 작업이 아니라 몇 초뿐입니다.

**RTO를 획기적으로: 복구는 프로젝트가 아니라 원클릭.** 백업 리스토어도, 수동 이미지 승격도, 새벽 3시의 스크립트도 필요 없습니다. 일관성 그룹이 연결된 VM들을 부팅 순서대로 함께 되살리고 Re-IP도 자동으로 처리하며, 페일오버는 원클릭입니다.

**DR의 모든 단계를 기본 제공:**

- **복제**: 준동기로 복제하고 복구 지점을 VM 밖에 보관하므로, 게스트 안의 랜섬웨어는 보호를 멈추거나 복구 지점을 지울 수 없습니다.
- **계획**: 일관성 그룹, 부팅 순서, DR 사이트용 Re-IP.
- **테스트**: 보호를 계속하면서 운영 환경과 격리된 시뮬레이션 VM으로 언제든지.
- **페일오버**: 애플리케이션 전체를 원클릭으로.
- **페일백**: 원래 사이트가 준비되면 단계적으로 원본으로 복귀하며, 네이티브 도구에 필요한 수동 정리나 전체 재동기화가 없습니다.
- **랜섬웨어 복구**: 어젯밤 백업이 아니라 공격 직전 시점으로 롤백하며, AI 탐지가 의심스러운 활동을 일찍 알려 줍니다.
- **이력 보관**: 규정 준수와 깊은 롤백을 위한 장기 아카이브.
- **하이퍼바이저를 넘어서**: Proxmox VE와 oVirt 또는 OLVM 사이에서 어느 방향으로든 복제.

DR 사이트에서는 이미 가진 스토리지에 기록합니다. Proxmox VE에서는 LVM, ZFS, Ceph, 디렉터리 스토리지입니다. 컨테이너도 Proxmox VE 사이트 간에 VM과 똑같이 보호됩니다.

Proxmox는 좋은 부품을 제공합니다. 로컬 스토리지 이중화, 빠른 마이그레이션, 탄탄한 백업. 하지만 기계의 속도로 움직이는 공격에는 완성된 운영이 필요합니다. 몇 초의 RPO, 원클릭 복구, 그리고 아무도 모르게 오늘 바로 돌릴 수 있는 DR 테스트입니다.

---

[7일 무료 체험](https://kvmdr.ai/ko/free-trial/)으로 직접 랩에서 사용해 보거나, [KVMDR 커뮤니티 페이지](https://kvmdr.ai/ko/community.html)에서 사용 방법 영상을 보거나, [KVMDR DR Academy](https://academy.kvmdr.ai/?lang=ko)에서 이 모든 것의 바탕이 되는 DR 기초를 배워 보세요.
