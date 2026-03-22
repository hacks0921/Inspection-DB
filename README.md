# README.md (Inspection-DB)

🏭 **Factory Inspection System (MariaDB + PyQt6)**

이 프로젝트는 공장 내 검사 결과를 MariaDB 데이터베이스에 자동으로 적재하고 관리하기 위한 데스크탑 애플리케이션입니다. 
기존 Gradio 기반 웹 인터페이스를 PyQt6 기반의 고성능 데스크탑 앱으로 전환하여 더욱 직관적인 사용자 경험을 제공합니다.

---

## 🚀 주요 기능 (Key Features)

1. **하이브리드 데이터 입력**:
   - 사용자가 직접 검사 데이터(ID, 불량명, 수준)를 입력할 수 있습니다.
   - [🎲 랜덤 생성] 버튼을 통해 테스트용 데이터를 즉시 생성할 수 있습니다.
2. **자동 업데이트(Upsert)**:
   - 동일한 Panel ID가 입력되면 에러 없이 기존 기록을 자동으로 수정(Update)합니다.
3. **실시간 로그 모니터링**:
   - UI 하단의 로그 창을 통해 데이터베이스 적재 상태를 실시간으로 확인할 수 있습니다.
4. **신입사원 친화적 코드**:
   - 모든 코드에 상세한 한국어 주석과 로깅 시스템이 반영되어 있습니다.

---

## 🛠️ 개발 환경 (System Environment)

- **언어**: Python 3.x
- **UI 프레임워크**: PyQt6
- **데이터베이스**: MariaDB (10.x 이상 권장)
- **라이브러리**: `mariadb`, `python-dotenv`

---

## ⚙️ 설정 방법 (Setup)

### 1. 라이브러리 설치
```bash
pip install PyQt6 mariadb python-dotenv
```

### 2. 환경 변수 설정
프로젝트 루트에 `.env` 파일을 생성하고 다음 정보를 입력합니다:
```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=여러분의_비밀번호
DB_NAME=inspection_db
```

### 3. 데이터베이스 초기화
최초 실행 시 테이블 구조를 생성해야 합니다:
```bash
python init_db.py
```

---

## 🏃 실행 방법 (Execution)

데스크탑 애플리케이션을 실행하려면 다음 명령어를 입력합니다:
```bash
python main_pyqt.py
```

---

## 📂 파일 구조 (File Structure)

- `main_pyqt.py`: PyQt6 기반의 메인 애플리케이션 코드
- `init_db.py`: 데이터베이스 및 테이블 초기화 스크립트
- `find_datadir.py`: MariaDB 데이터 경로 확인 유틸리티
- `.env`: 환경 변수 설정 파일 (보안상 공유 금지)
- `README.md`: 프로젝트 안내서

---

## 👨‍💻 작성자 (Author)
- [hacks0921](https://github.com/hacks0921)
