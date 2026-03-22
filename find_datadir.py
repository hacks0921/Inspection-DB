import mariadb
import os
import logging
from dotenv import load_dotenv

# 로깅 설정: 시간, 로그 레벨, 메시지를 출력하도록 설정합니다.
# 신입사원 참고: logging은 print보다 체계적으로 프로그램의 상태를 기록할 수 있는 표준 라이브러리입니다.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# .env 파일에서 데이터베이스 접속 정보를 로드합니다.
load_dotenv()

def find_mariadb_datadir():
    """
    MariaDB의 실제 데이터 저장 경로(datadir)를 조회하는 함수입니다.
    """
    logging.info("MariaDB 데이터 디렉토리 조회를 시작합니다.")
    
    try:
        # 환경 변수에서 접속 정보를 가져옵니다.
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        host = os.getenv("DB_HOST", "127.0.0.1")
        port = int(os.getenv("DB_PORT", 3306))
        
        logging.info(f"DB 접속 시도 중... (Host: {host}, Port: {port}, User: {user})")
        
        # MariaDB에 연결합니다.
        conn = mariadb.connect(
            user=user,
            password=password,
            host=host,
            port=port
        )
        
        # SQL 쿼리를 실행하기 위한 커서를 생성합니다.
        cur = conn.cursor()
        
        # 'datadir' 변수 값을 조회하는 쿼리입니다.
        query = "SHOW VARIABLES LIKE 'datadir'"
        logging.info(f"쿼리 실행: {query}")
        cur.execute(query)
        
        # 결과를 한 행 가져옵니다.
        row = cur.fetchone()
        
        if row:
            # row[0]은 변수명('datadir'), row[1]은 실제 경로 값입니다.
            datadir_path = row[1]
            logging.info(f"조회 성공! 데이터 경로: {datadir_path}")
            print(f"\n[결과] MariaDB Data Directory: {datadir_path}\n")
        else:
            logging.warning("데이터 경로를 찾을 수 없습니다.")
            
        # 자원을 반납합니다. (연결 종료)
        cur.close()
        conn.close()
        logging.info("DB 연결을 안전하게 종료했습니다.")
        
    except mariadb.Error as e:
        # MariaDB 라이브러리 관련 오류 발생 시 처리
        logging.error(f"MariaDB 접속 중 오류 발생: {e}")
    except Exception as e:
        # 그 외 일반적인 Python 실행 오류 처리
        logging.error(f"예상치 못한 오류 발생: {e}")

if __name__ == "__main__":
    find_mariadb_datadir()
