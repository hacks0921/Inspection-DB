import os
import sys
import random
import string
import mariadb
import logging
from dotenv import load_dotenv

# PyQt6 관련 모듈 임포트
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# 로깅 설정: 애플리케이션의 실행 흐름과 오류를 기록합니다.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# .env 파일에서 데이터베이스 접속 정보 등 환경 변수를 로드합니다.
load_dotenv()

# 데이터베이스 연결 정보를 딕셔너리 형태로 관리합니다.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "inspection_db")
}

# 검사 데이터 생성을 위한 샘플 리스트입니다.
DEFECT_NAMES = ["스크래치", "치수불량", "오염", "납땜불량", "부품누락", "크랙", "변색"]
LEVELS = ["상", "중", "하", "High", "Mid", "Low", "A", "B", "C"]

# --- 비즈니스 로직 (기존 함수 유지) ---

def generate_random_data():
    """임의의 검사 데이터를 생성합니다."""
    pand_id = "".join(random.choices(string.ascii_uppercase, k=3))
    defect_name = random.choice(DEFECT_NAMES)
    level = random.choice(LEVELS)
    logging.info(f"랜덤 데이터 생성 완료: ID={pand_id}, 불량={defect_name}, 수준={level}")
    return pand_id, defect_name, level

def save_to_mariadb(pand_id, defect_name, level):
    """생성된 검사 데이터를 MariaDB 테이블에 저장합니다."""
    try:
        logging.info(f"DB 저장/업데이트 시도 중... (ID: {pand_id})")
        conn = mariadb.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # INSERT ... ON DUPLICATE KEY UPDATE: 
        # 신입사원 참고: 동일한 pand_id가 있으면 업데이트하고, 없으면 새로 삽입하는 효율적인 쿼리입니다.
        insert_query = """
        INSERT INTO inspection_results (pand_id, defect_name, level)
        VALUES (?, ?, ?)
        ON DUPLICATE KEY UPDATE
            defect_name = VALUES(defect_name),
            level = VALUES(level),
            created_at = CURRENT_TIMESTAMP
        """
        # 데이터 삽입 또는 업데이트 실행
        cur.execute(insert_query, (pand_id, defect_name, level))
        conn.commit()
        
        cur.close()
        conn.close()
        logging.info("DB 저장 성공")
        return "✅ 데이터가 성공적으로 DB에 적재되었습니다!"
    except mariadb.Error as e:
        error_msg = f"❌ DB 저장 중 오류 발생: {e}"
        logging.error(error_msg)
        return error_msg

# --- PyQt6 UI 클래스 정의 ---

class InspectionApp(QMainWindow):
    """
    메인 애플리케이션 윈도우 클래스입니다.
    신입사원 참고: 이제 사용자가 직접 입력할 수 있도록 편집 가능 모드로 전환되었습니다.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        # 창 제목 및 크기 설정
        self.setWindowTitle("Factory Inspection System (PyQt6)")
        self.setFixedWidth(500)
        self.setFixedHeight(500)

        # 중앙 위젯 및 메인 레이아웃 설정
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # 제목 레이블
        title_label = QLabel("🏭 검사 결과 관리 시스템")
        title_label.setFont(QFont("Malgun Gothic", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # 안내 문구
        info_label = QLabel("데이터를 직접 입력하거나 '랜덤 생성' 버튼을 누르세요.")
        info_label.setStyleSheet("color: #666;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info_label)

        # 데이터 표시/입력 영역 (PandID, 불량명, 수준)
        data_layout = QVBoxLayout()
        # 신입사원 참고: create_input_row에서 read_only=False로 설정하여 편집이 가능합니다.
        self.id_input = self.create_input_row(data_layout, "Panel ID:", "예: AAA")
        self.defect_input = self.create_input_row(data_layout, "불량명:", "예: 스크래치")
        self.level_input = self.create_input_row(data_layout, "수준:", "예: 상/중/하")
        
        main_layout.addLayout(data_layout)

        # 버튼 영역 (랜덤 생성 / 저장)
        btn_layout = QHBoxLayout()
        
        # 1. 랜덤 생성 버튼
        self.random_btn = QPushButton("🎲 랜덤 데이터 생성")
        self.random_btn.setFixedHeight(40)
        self.random_btn.clicked.connect(self.on_random_gen_clicked)
        btn_layout.addWidget(self.random_btn)

        # 2. 저장/업데이트 버튼
        self.save_btn = QPushButton("💾 DB에 저장/업데이트")
        self.save_btn.setFixedHeight(40)
        self.save_btn.setStyleSheet("background-color: #28a745; color: white; font-weight: bold; border-radius: 5px;")
        self.save_btn.clicked.connect(self.on_save_clicked)
        btn_layout.addWidget(self.save_btn)

        main_layout.addLayout(btn_layout)

        # 상태 메시지 표시 영역
        main_layout.addWidget(QLabel("수행 로그:"))
        self.status_display = QTextEdit()
        self.status_display.setReadOnly(True)
        self.status_display.setFixedHeight(120)
        self.status_display.setStyleSheet("background-color: #F8F9FA; border: 1px solid #DEE2E6;")
        main_layout.addWidget(self.status_display)

        logging.info("PyQt6 UI (편집 가능 버전) 초기화가 완료되었습니다.")

    def create_input_row(self, layout, label_text, placeholder):
        """입력 라벨과 편집 가능한 텍스트 박스 한 줄을 생성하여 레이아웃에 추가합니다."""
        row_layout = QHBoxLayout()
        label = QLabel(label_text)
        label.setFixedWidth(80)
        label.setFont(QFont("Malgun Gothic", 10))
        
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(placeholder)
        line_edit.setFixedHeight(30)
        # 신입사원 참고: 기본값이 편집 가능(ReadOnly=False)입니다.
        
        row_layout.addWidget(label)
        row_layout.addWidget(line_edit)
        layout.addLayout(row_layout)
        return line_edit

    def on_random_gen_clicked(self):
        """'랜덤 데이터 생성' 버튼 클릭 시 필드를 채워줍니다."""
        p_id, d_name, lvl = generate_random_data()
        self.id_input.setText(p_id)
        self.defect_input.setText(d_name)
        self.level_input.setText(lvl)
        self.status_display.append(f"이벤트: 랜덤 데이터가 생성되어 필드에 입력되었습니다.")

    def on_save_clicked(self):
        """'DB 저장' 버튼 클릭 시 현재 UI의 값을 가져와 DB에 저장합니다."""
        # 1. UI에서 현재 입력된 값 읽기
        p_id = self.id_input.text().strip()
        d_name = self.defect_input.text().strip()
        lvl = self.level_input.text().strip()
        
        # 2. 필수 값 체크
        if not p_id:
            self.status_display.append("⚠️ 오류: Panel ID를 입력해 주세요.")
            return

        logging.info(f"사용자가 데이터를 저장합니다: ID={p_id}")
        
        # 3. DB 저장 및 결과 표시
        db_status = save_to_mariadb(p_id, d_name, lvl)
        self.status_display.append(f"결과: [{p_id}] {db_status}")

if __name__ == "__main__":
    # QApplication 인스턴스 생성 (명령줄 인자 전달)
    app = QApplication(sys.argv)
    
    # 폰트 설정 (윈도우 한글 환경 최적화)
    app.setFont(QFont("Malgun Gothic", 9))
    
    # 메인 윈도우 생성 및 표시
    window = InspectionApp()
    window.show()
    
    logging.info("데스크탑 애플리케이션 서버를 시작합니다...")
    # 이벤트 루프 실행
    sys.exit(app.exec())
