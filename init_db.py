import mariadb
import os
import sys
import logging
from dotenv import load_dotenv

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# .env 파일에서 환경 변수를 로드합니다.
# 신입사원 참고: 프로젝트 루트의 .env 파일에 DB_USER, DB_PASSWORD 등이 정의되어 있어야 합니다.
load_dotenv()

def init_database():
    """
    데이터베이스와 필요한 테이블을 생성하여 초기 환경을 구축하는 함수입니다.
    """
    logging.info("데이터베이스 초기화 프로세스를 시작합니다.")
    
    try:
        # 환경 변수로부터 접속 정보를 읽어옵니다.
        db_user = os.getenv("DB_USER")
        db_password = os.getenv("DB_PASSWORD")
        db_host = os.getenv("DB_HOST", "127.0.0.1")
        db_port = int(os.getenv("DB_PORT", 3306))
        db_name = os.getenv("DB_NAME", "inspection_db")

        logging.info(f"DB 서버 연결 시도: {db_host}:{db_port} (User: {db_user})")
        
        # 1. MariaDB 서버에 연결 (특정 DB 선택 없이 서버 자체에 연결)
        conn = mariadb.connect(
            user=db_user,
            password=db_password,
            host=db_host,
            port=db_port
        )
        cur = conn.cursor()

        # 2. 데이터베이스 생성
        # IF NOT EXISTS를 사용하여 이미 존재할 경우 오류 없이 넘어갑니다.
        logging.info(f"데이터베이스 생성 확인: {db_name}")
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        
        # 3. 생성된 데이터베이스 선택
        logging.info(f"데이터베이스 선택: {db_name}")
        cur.execute(f"USE {db_name}")

        # 4. 검사 결과 저장용 테이블 생성
        # 신입사원 참고: pand_id에 UNIQUE를 추가하여 중복 방지 및 자동 업데이트(Upsert)가 가능하게 합니다.
        create_table_query = """
        CREATE TABLE IF NOT EXISTS inspection_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            pand_id VARCHAR(50) NOT NULL UNIQUE COMMENT '검사 대상 식별자 (중복 불가)',
            defect_name VARCHAR(100) NOT NULL COMMENT '발생한 불량의 이름',
            level VARCHAR(50) NOT NULL COMMENT '불량 수준 (상/중/하 등)',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '최종 기록 시간'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
        
        logging.info("검사 결과 테이블(inspection_results) 생성 확인 중...")
        cur.execute(create_table_query)
        
        # 변경 사항 확정
        conn.commit()
        logging.info("데이터베이스 및 테이블 준비가 완료되었습니다.")

        # 자원 정리
        cur.close()
        conn.close()
        logging.info("DB 연결을 종료했습니다.")

    except mariadb.Error as e:
        logging.error(f"MariaDB 초기화 중 DB 오류 발생: {e}")
        # 초기화 실패 시 프로그램의 후속 작업이 불가능할 수 있으므로 상황에 따라 종료 고려
        # sys.exit(1)
    except Exception as e:
        logging.error(f"초기화 중 예상치 못한 오류 발생: {e}")

if __name__ == "__main__":
    init_database()
