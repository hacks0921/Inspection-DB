import os
import random
import string
import mariadb
import gradio as gr
import logging
from dotenv import load_dotenv

# 로깅 설정: 애플리케이션의 실행 흐름과 오류를 기록합니다.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# .env 파일에서 데이터베이스 접속 정보 등 환경 변수를 로드합니다.
load_dotenv()

# 데이터베이스 연결 정보를 딕셔너리 형태로 관리합니다.
# 신입사원 참고: **DB_CONFIG 형식을 사용하여 mariadb.connect()에 인자를 한꺼번에 전달할 수 있습니다.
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

def generate_random_data():
    """
    임의의 검사 데이터를 생성하는 비즈니스 로직 함수입니다.
    
    Returns:
        tuple: (PandID, 불량명, 수준)
    """
    # 영문 대문자 3자리 랜덤 생성
    pand_id = "".join(random.choices(string.ascii_uppercase, k=3))
    # 리스트에서 하나를 무작위로 선택
    defect_name = random.choice(DEFECT_NAMES)
    level = random.choice(LEVELS)
    
    logging.info(f"랜덤 데이터 생성 완료: ID={pand_id}, 불량={defect_name}, 수준={level}")
    return pand_id, defect_name, level

def save_to_mariadb(pand_id, defect_name, level):
    """
    생성된 검사 데이터를 MariaDB 테이블에 저장합니다.
    
    Args:
        pand_id (str): 검사 대상 ID
        defect_name (str): 불량명
        level (str): 불량 수준
    
    Returns:
        str: 작업 결과의 성공/실패 메시지
    """
    try:
        logging.info(f"DB 저장 시도 중... (ID: {pand_id})")
        # DB 연결 객체 생성
        conn = mariadb.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # INSERT 쿼리 작성 (Placeholder '?' 사용으로 SQL Injection 방지)
        insert_query = """
        INSERT INTO inspection_results (pand_id, defect_name, level)
        VALUES (?, ?, ?)
        """
        # 데이터 삽입 실행
        cur.execute(insert_query, (pand_id, defect_name, level))
        # 트랜잭션 확정 (반드시 실행해야 실시간 반영됨)
        conn.commit()
        
        # 사용한 자원 반납
        cur.close()
        conn.close()
        
        logging.info("DB 저장 성공")
        return "✅ 데이터가 성공적으로 DB에 적재되었습니다!"
    except mariadb.Error as e:
        error_msg = f"❌ DB 저장 중 오류 발생: {e}"
        logging.error(error_msg)
        return error_msg

def handle_update():
    """
    Gradio UI의 '업데이트' 버튼 클릭 시 호출되는 핸들러 함수입니다.
    데이터를 생성하고 저장한 뒤 UI에 표시할 값들을 반환합니다.
    """
    logging.info("사용자가 '업데이트' 버튼을 클릭했습니다.")
    # 1. 랜덤 데이터 생성
    p_id, d_name, lvl = generate_random_data()
    # 2. DB 저장 및 결과 메시지 수신
    db_status = save_to_mariadb(p_id, d_name, lvl)
    # UI의 4개 컴포넌트(텍스트박스 3개, 라벨 1개)에 대응하는 값을 순서대로 반환
    return p_id, d_name, lvl, db_status

# Gradio 인터페이스 구성 (Blocks API 사용)
# 신입사원 참고: Blocks는 복잡한 레이아웃을 구성할 때 사용하는 Gradio의 강력한 기능입니다.
with gr.Blocks(title="검사 데이터 자동 적재 시스템") as demo:
    gr.Markdown("# 🏭 검사 결과 랜덤 생성 및 자동 적재")
    gr.Markdown("이 도구는 임의의 검사 결과를 생성하고 **'업데이트'** 버튼을 누르면 즉시 MariaDB에 저장합니다.")
    
    # 가로 한 줄에 3개의 입력창 배치
    with gr.Row():
        pand_id_out = gr.Textbox(label="PandID", placeholder="랜덤 생성 항목", interactive=False)
        defect_name_out = gr.Textbox(label="불량명", placeholder="랜덤 생성 항목", interactive=False)
        level_out = gr.Textbox(label="수준", placeholder="랜덤 생성 항목", interactive=False)
    
    # 결과 요약 상태창
    status_out = gr.Label(label="수행 상태", value="대기 중...")
    
    # 동작 버튼 생성
    update_btn = gr.Button("업데이트 (데이터 생성 및 DB 저장)", variant="primary")
    
    # 버튼 이벤트 연결: 클릭 시 handle_update 함수를 실행하고 결과를 각 컴포넌트에 할당
    update_btn.click(
        fn=handle_update,
        inputs=[],
        outputs=[pand_id_out, defect_name_out, level_out, status_out]
    )

    logging.info("Gradio 인터페이스 구성이 완료되었습니다.")

if __name__ == "__main__":
    # Gradio 앱 시작 (로컬 환경: http://127.0.0.1:7860)
    # 신입사원 참고: launch() 호출 시 포트 번호 등을 커스터마이징 할 수 있습니다.
    logging.info("서버를 시작합니다...")
    demo.launch(share=False)
