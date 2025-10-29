import time
import logging
import mysql.connector
import schedule
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BackgroundBot:
    def __init__(self):
        self.db_config = {
            'host': 'mysql',
            'user': 'appuser',
            'password': 'apppassword',
            'database': 'myapp',
            'port': 3306
        }
        
    def connect_db(self):
        try:
            conn = mysql.connector.connect(**self.db_config)
            return conn
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            return None
    
    def create_table_if_not_exists(self):
        conn = self.connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS bot_logs (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        message TEXT,
                        bot_name VARCHAR(100)
                    )
                ''')
                conn.commit()
                logger.info("Bot logs table ready")
            except Exception as e:
                logger.error(f"Error creating table: {e}")
            finally:
                conn.close()
    
    def log_activity(self, message):
        conn = self.connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO bot_logs (message, bot_name) VALUES (%s, %s)",
                    (message, "background_bot")
                )
                conn.commit()
                logger.info(f"Logged: {message}")
            except Exception as e:
                logger.error(f"Error logging activity: {e}")
            finally:
                conn.close()
    
    def scheduled_task(self):
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"Scheduled task executed at {current_time}"
        self.log_activity(message)
        print(f"🤖 Bot: {message}")
    
    def background_work(self):
        counter = 0
        while True:
            try:
                counter += 1
                message = f"Background work iteration #{counter}"
                self.log_activity(message)
                print(f"🤖 Bot working... {message}")
                
                schedule.run_pending()
                time.sleep(60)
                
            except KeyboardInterrupt:
                logger.info("Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Bot error: {e}")
                time.sleep(30)

def main():
    bot = BackgroundBot()
    
    logger.info("Starting background bot...")
    bot.create_table_if_not_exists()
    bot.log_activity("Bot started")
    
    schedule.every(5).minutes.do(bot.scheduled_task)
    schedule.every().hour.do(lambda: bot.log_activity("Hourly check"))
    
    try:
        bot.background_work()
    except KeyboardInterrupt:
        bot.log_activity("Bot stopped")
        logger.info("Bot shutdown complete")

if __name__ == "__main__":
    main()
