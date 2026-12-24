![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-cover-ko.png)

VMware를 떠나는 많은 팀이 새 Proxmox 클러스터가 올라오자마자 VM 이전을 시작하고 싶어 합니다. 처음 몇 대는 문제없이 옮겨집니다. 그런데 한 대는 부팅되지 않고, 다른 한 대는 드라이버가 필요하고, 세 번째에는 아무도 몰랐던 스냅샷 체인이 있어서 주말 전환 작업이 일주일로 늘어납니다.

이를 막는 것이 디스커버리입니다. 이전 일정을 하나라도 잡기 전에 vCenter의 모든 VM을 살펴보고, 어떤 VM이 깔끔하게 옮겨지고, 어떤 VM에 중단 시간이 필요하며, 어떤 VM을 먼저 고쳐야 하는지 파악하는 것입니다. 몇 분이면 끝나고 주말을 지켜 줍니다.

## 디스커버리 없이 생기는 일

* **모든 VM을 똑같이 다룬다.** 짧은 전환만으로 웜 이전이 가능한 VM도 있고, 전원을 끄고 옮기는 콜드 이전이 필요한 VM도 있습니다. 모두 같은 방식으로 계획하면 중단 시간을 낭비하거나, 주의가 필요했던 VM을 망가뜨립니다.
* **당일 밤에 문제가 드러난다.** 지원되지 않는 디스크 형식, 빠진 드라이버, 오래된 스냅샷 체인, 패스스루 장치가 이전 도중에 작업을 멈춰 세웁니다. 고칠 시간이 가장 없을 때입니다.
* **작업 순서가 없다.** 쉬운 것과 어려운 것의 목록이 없으면 합리적인 순서도 없습니다. 금방 끝날 VM이 문제 있는 VM 뒤에서 기다립니다.
* **경영진에게 설명할 수 없다.** 준비 상태 보고서가 없으면 몇 대가 준비됐는지, 이전에 얼마나 걸리는지, 무엇이 필요한지 아무도 답하지 못합니다.

## 좋은 이전 디스커버리란

* **읽기 전용.** vCenter를 읽기만 하고 아무것도 바꾸지 않습니다. 그래서 운영 환경에서도 부담 없이 돌릴 수 있고 승인도 쉽습니다.
* **VM별 판정.** 모든 VM에 웜 이전, 콜드 이전, 먼저 변경 필요 가운데 하나의 명확한 판정과 그 이유가 붙습니다.
* **계획으로 끝난다.** 그대로 이전 웨이브와 일정으로 옮길 수 있는 준비 상태 보고서입니다.

## KVMDR Discover for Migrator

[KVMDR Discover for Migrator](https://kvmdr.ai/community) (베타)는 내 Proxmox VE에서 작은 읽기 전용 컨테이너로 실행되며, 네트워크를 통해 vCenter를 읽습니다. 모든 VM에 대해 다음을 보여 줍니다.

* Proxmox로 웜 이전이 가능한지
* 콜드 이전이 필요한지
* 먼저 변경이 필요한지, 필요하다면 어떤 변경인지

![KVMDR Discover for Migrator 작동 방식](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-flow-ko.png)

PDF 준비 상태 보고서가 있으면 당일 밤에 문제를 발견하는 대신, 자신 있게 일정을 잡을 수 있는 이전 계획을 얻습니다. vCenter에는 아무것도 바꾸지 않으며, 라이선스가 필요 없고 무료입니다.

## 이전 디스커버리 체크리스트

첫 이전 일정을 잡기 전에, 다음 질문에 모두 답할 수 있는지 확인하세요.

- [ ] vCenter의 모든 VM과 담당자, 중요도
- [ ] 웜 이전 가능한 VM, 콜드 이전이 필요한 VM, 먼저 변경이 필요한 VM
- [ ] 이전 전에 삭제하거나 통합해야 할 스냅샷
- [ ] 디스크 형식, 패스스루 장치 등 Proxmox에서 다르게 다루는 것
- [ ] 이전 전에 VirtIO 드라이버를 설치해야 하는 Windows VM
- [ ] 각 VM이 허용할 수 있는 중단 시간과 그 시간대
- [ ] 웨이브별 Proxmox 쪽 스토리지와 네트워크 준비
- [ ] 웨이브 순서: 웜 이전 먼저, 문제 있는 VM은 마지막
- [ ] 이전 후 각 VM의 테스트 방법과 롤백 계획
- [ ] Proxmox로 옮긴 VM을 어떻게 보호할지

## 디스커버리, 계획, 그리고 이전

![이전 웨이브](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-waves-ko.png)

* **디스커버리:** [KVMDR Discover for Migrator](https://kvmdr.ai/community)로 vCenter에서 돌고 있는 것을 파악합니다.
* **계획:** 보고서로 웨이브를 짭니다. 웜 이전을 먼저, 다음은 콜드 이전, 마지막으로 변경이 필요한 VM입니다.
* **보호:** VM과 컨테이너를 Proxmox VE로 옮긴 뒤에는 [KVMDR](https://kvmdr.ai/ko/free-trial/)로 복구 가능한 상태를 유지하고, DR 쪽 사이징은 KVMDR Discover for Proxmox로 하세요.

디스커버리로 시작한 이전은 일정대로 끝납니다.

**무료 도구 받기:** [kvmdr.ai/community](https://kvmdr.ai/community)
