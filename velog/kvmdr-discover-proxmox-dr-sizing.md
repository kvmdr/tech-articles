![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/kvmdr-discover-cover-ko.png)

Proxmox 클러스터의 DR 사이징은 대개 스프레드시트와 몇 가지 추측에서 시작합니다. DR 사이트에 스토리지가 얼마나 필요할까요? 바쁜 날 복제는 대역폭을 얼마나 쓸까요? 애초에 DR 사이트에서 보호하려는 게스트를 모두 실행할 수 있을까요?

답은 이미 클러스터 안에 있습니다. 게스트, 실제 디스크 사용량, 하루에 쓰는 양, DR 사이트의 여유 자원. 그래서 이것을 읽는 작은 도구를 만들었습니다. **KVMDR Discover**는 Proxmox VE용 읽기 전용 컨테이너입니다. 읽기 전용 API 토큰으로 클러스터를 읽고, 여러분만 답할 수 있는 몇 가지 질문과 함께 PDF 보고서를 만듭니다. Apache License 2.0 오픈 소스입니다.

## 읽는 내용

* **노드:** CPU, 스레드 수, 메모리, 브리지
* **스토리지:** 유형, 공유 여부, 용량과 사용량. Ceph, 백업 작업, 복제 작업, HA도 포함
* **모든 게스트:** vCPU, 메모리, 디스크 크기, 실제 사용량, 그리고 **30일간의 쓰기 기록** (여기서 일일 변경량을 구합니다)
* **VM 내부:** 게스트 에이전트가 실행 중인지, Windows VM의 VirtIO 드라이버

보내는 것은 GET 요청뿐이며, 토큰의 역할은 PVEAuditor입니다. 클러스터의 어떤 것도 바꾸지 않습니다.

## 보고서로 알 수 있는 것

* **DR 스토리지, 저장소, 전체 스토리지** (사용 중인 데이터 또는 디스크 전체 크기 기준)
* 변경을 따라잡기 위한 **평균 대역폭과 최대 대역폭**
* **DR 사이트에서 보호할 게스트를 실행할 수 있는지:** 메모리, 노드 배치, CPU 스레드당 vCPU, 스토리지, 네트워크
* 사이트 연결을 보여 주는 **구성도**. DR 사이트의 게스트도 보호하면 양방향으로

원본 데이터는 PDF 안에 `discover-data.json`과 `discover-guests.csv`로 첨부되므로 숫자의 근거를 그대로 확인할 수 있습니다. 보고서는 한국어, 영어, 일본어로 만들 수 있습니다.

저희 랩에서는 사용 중인 데이터 171 GB인 게스트 13대가 일일 변경량 99 GB, 평균 9.2 Mbps, 가장 바쁜 30분 동안 544 Mbps, DR 스토리지 2.0 TB, 저장소 8.5 TB로 나왔습니다. DR 호스트의 메모리가 모든 게스트를 실행하기에 부족하다는 점도 짚어 주었습니다. 장애가 나기 전에 알아야 할 것이 바로 이런 것입니다. 저희 랩에서 만든 [샘플 보고서](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-ko.pdf)(이름은 가렸습니다)도 확인해 보세요. [영어판](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-en.pdf)도 있습니다.

![보고서 요약](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-report-ko.jpg)

## 설치

**Proxmox VE 9.1 이상:** CT 템플릿을 둘 수 있는 스토리지를 선택하고 CT Templates를 연 다음, Pull from OCI Registry에 다음을 입력합니다.

```
ghcr.io/ravi-gitprime/kvmdr-discover:latest
```

**모든 버전:** [릴리스 페이지](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest)에서 `kvmdr-discover-2.0.0_amd64.tar.xz`를 내려받아 CT Templates에 업로드합니다.

이 템플릿으로 컨테이너를 만듭니다.

* 비특권 컨테이너
* 코어 1개, 메모리 512 MiB, 디스크 1 GiB
* Proxmox 노드에 닿는 브리지에 네트워크 인터페이스 1개 (고정 IP가 가장 쉽지만 DHCP도 됩니다)

설정한 비밀번호는 쓰이지 않습니다. 로그인이 없습니다. 컨테이너를 시작하고 콘솔을 열면 접속할 주소, 방화벽 규칙, 액세스 코드, 인증서 지문이 표시됩니다. Enter를 누르면 다시 표시됩니다.

![Proxmox 콘솔에 표시되는 Discover](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-console.jpg)

## 열어야 할 포트는 하나

Discover는 HTTPS 포트 하나만 씁니다. 보안팀에 요청할 내용이 콘솔에 그대로 표시됩니다.

* 브라우저에서 컨테이너로: **TCP 8442**
* 컨테이너에서 각 Proxmox 노드로: **TCP 8006**

8442는 443이나 8443과 혼동되지 않도록 고른 번호입니다.

## 사이트마다 읽기 전용 토큰 하나

토큰 이름은 사이트마다 다르게 씁니다. 첫 번째 명령은 이전 실행에서 남은 토큰이 있으면 삭제하므로, 토큰과 시크릿은 항상 새것입니다. 운영 클러스터의 아무 노드에서:

```sh
pveum user token remove root@pam discoverprod 2>/dev/null
pveum user token add root@pam discoverprod --privsep 1
pveum acl modify / --tokens 'root@pam!discoverprod' --roles PVEAuditor
```

DR 사이트에서는 `discoverdr`로 똑같이 합니다. Discover는 읽기 전에 토큰이 `/`에 PVEAuditor 권한을 가졌는지 확인하고, 읽기에 필요한 것보다 권한이 많으면 경고합니다.

![클러스터 추가 화면. 실행할 명령도 표시됩니다](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-add-ko.jpg)

## 처음 읽기 전에 인증서 확인

Discover가 처음 접속하는 노드에서는 노드 인증서의 SHA-256 지문을 보여 주고 기다립니다. Proxmox에서 노드를 선택하고 System, Certificates를 연 다음 `pve-ssl.pem` (직접 넣은 인증서가 있다면 그것)을 선택하고 View Certificate를 클릭합니다. 노드에서 `pvenode cert info`를 실행해도 확인할 수 있습니다.

![Proxmox에 표시되는 지문](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-proxmox-cert.jpg)

두 지문이 일치하면 확인란을 선택하고 '신뢰하고 읽기'를 클릭합니다. 그 뒤로는 이 지문이 고정됩니다.

![Discover에 표시되는 같은 지문](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-trust-ko.jpg)

## 게스트를 고르고 몇 가지 질문에 답하기

DR 사이트의 게스트와 Discover 자신은 처음부터 선택이 해제되어 있습니다. 템플릿은 제외됩니다. DR 사이트의 게스트를 선택하면 반대 방향으로도 보호합니다.

질문은 여러분만 답할 수 있는 것들입니다. 사이트 간 회선, 복구 시간 목표, 월별과 연별 지점을 몇 개 보관할지, 따르는 규정, 지금 무엇으로 게스트를 보호하는지, 그리고 저장소를 둘 위치. 저장소는 '이미 있음'을 고르면 Discover가 찾은 공유 스토리지 (NFS, iSCSI, ZFS over iSCSI, 공유 LVM, 공유 디렉터리) 중에서 고를 수 있고 실제 여유 공간이 쓰입니다. '계획 중'이면 직접 입력합니다.

## 믿을 수 있게 만든 설계

클러스터를 읽는 도구라면 그만한 신뢰를 얻어야 합니다. Discover는 GET 요청만 보내고 토큰 역할은 PVEAuditor이며, 읽기에 필요한 것보다 권한이 많으면 경고합니다. 토큰은 사이트마다 따로 쓰고, 설정 명령은 이전 실행에서 남은 토큰을 지웁니다. 노드 인증서는 Proxmox의 지문과 비교한 뒤에만 고정합니다. 여는 포트는 TCP 8442 하나이며, 요청할 방화벽 규칙을 그대로 보여 줍니다. OCI 이미지에는 셸도, 로그인도, 패키지 관리자도 없습니다. 읽은 내용은 메모리에만 있고, 밖으로 나가는 것은 내려받은 PDF뿐입니다. 그리고 모두 오픈 소스입니다.

## 데이터는 여러분 곁에

Discover가 읽은 내용은 삭제하거나 컨테이너를 멈출 때까지 컨테이너 메모리 안에만 있습니다. 밖으로 나가는 것은 내려받은 PDF뿐입니다. 다 쓰고 나면 '삭제'를 누르고, 컨테이너를 지우고, 토큰도 삭제합니다.

```sh
pveum user token remove root@pam discoverprod
pveum user token remove root@pam discoverdr
```

## 받는 곳

* 소스: [github.com/ravi-gitprime/kvmdr-discover](https://github.com/ravi-gitprime/kvmdr-discover)
* 릴리스 2.0.0: [클래식 템플릿과 OCI 이미지](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest)
* 이미지: `ghcr.io/ravi-gitprime/kvmdr-discover:latest`

보고서 내용은 어떤 DR 계획에도 쓸 수 있습니다. Issue와 Pull Request도 환영합니다.
