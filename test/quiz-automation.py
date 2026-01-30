"""
QuizMaster Pro - Complete Test Automation Suite
Author: [Your Name]
Test Report Generator with Screenshots, Screen Recording, and Logs
"""

import os
import sys
import time
import json
import threading
import datetime
import traceback
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import logging

class ScreenRecorder:
    """Simple screen recorder"""
    
    def __init__(self, output_path):
        self.output_path = output_path
        self.recording = False
        self.thread = None
        
    def start_recording(self):
        """Start screen recording"""
        try:
            import pyautogui
            import cv2
            import numpy as np
            
            self.recording = True
            screen_size = pyautogui.size()
            
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            fps = 10
            
            self.video_writer = cv2.VideoWriter(
                str(self.output_path), 
                fourcc, 
                fps, 
                screen_size
            )
            
            def record():
                while self.recording:
                    try:
                        img = pyautogui.screenshot()
                        frame = np.array(img)
                        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                        self.video_writer.write(frame)
                        time.sleep(1/fps)
                    except:
                        break
            
            self.thread = threading.Thread(target=record)
            self.thread.start()
            
            return True
            
        except ImportError:
            print("⚠️  Install for screen recording: pip install pyautogui opencv-python numpy")
            return False
        except Exception as e:
            print(f"⚠️  Screen recording failed: {e}")
            return False
    
    def stop_recording(self):
        """Stop screen recording"""
        self.recording = False
        if self.thread:
            self.thread.join(timeout=5)
        if hasattr(self, 'video_writer'):
            self.video_writer.release()

class QuizTestAutomation:
    """Complete test automation for Quiz Application"""
    
    VERSION = "2.0.0"
    
    def __init__(self):
        self.driver = None
        self.recorder = None
        self.test_session_id = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        self.test_results = []
        self.screenshots_taken = []
        self.interaction_logs = []
        self.errors_encountered = []
        self.console_messages = []
        
        # Setup directories
        self.setup_directories()
        
        # Setup logging
        self.setup_logging()
    
    def setup_directories(self):
        """Create directories for test artifacts"""
        self.directories = {
            'screenshots': Path('test_results/screenshots') / self.test_session_id,
            'logs': Path('test_results/logs'),
            'reports': Path('test_results/reports'),
            'videos': Path('test_results/videos'),
            'selenium_logs': Path('test_results/selenium_logs') / self.test_session_id
        }
        
        for dir_path in self.directories.values():
            dir_path.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Test Session: {self.test_session_id}")
        print(f"📁 Artifacts will be saved in 'test_results/' folder")
    
    def setup_logging(self):
        """Setup logging system"""
        import logging
        
        # Main log file
        log_file = self.directories['logs'] / f'test_{self.test_session_id}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%H:%M:%S',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Interaction log file
        interaction_file = self.directories['selenium_logs'] / 'interactions.log'
        interaction_handler = logging.FileHandler(interaction_file, encoding='utf-8')
        interaction_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
        
        self.interaction_logger = logging.getLogger('interactions')
        self.interaction_logger.addHandler(interaction_handler)
        self.interaction_logger.setLevel(logging.INFO)
        
        # Error log file
        error_file = self.directories['logs'] / f'errors_{self.test_session_id}.log'
        error_handler = logging.FileHandler(error_file, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s\n'))
        
        error_logger = logging.getLogger('errors')
        error_logger.addHandler(error_handler)
        
        self.logger = logging.getLogger(__name__)
        
        # Log start
        self.logger.info("=" * 60)
        self.logger.info(f"QUIZ TEST STARTED - {self.test_session_id}")
        self.logger.info("=" * 60)
    
    def log_interaction(self, action, details="", element_text=""):
        """Log an interaction"""
        timestamp = datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]
        log_entry = f"{timestamp} - {action:20} {element_text:30} {details}"
        
        self.interaction_logs.append(log_entry)
        self.interaction_logger.info(log_entry)
        print(f"  {log_entry}")
    
    def log_error(self, error_type, message):
        """Log an error"""
        error_entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'type': error_type,
            'message': message,
            'traceback': traceback.format_exc()
        }
        
        self.errors_encountered.append(error_entry)
        
        # Log to error file
        error_logger = logging.getLogger('errors')
        error_logger.error(f"[{error_type}] {message}")
    
    def capture_console_messages(self):
        """Capture JavaScript console messages"""
        try:
            # Inject JavaScript to capture console
            js_code = """
            // Create storage for console messages
            if (!window._quizConsole) {
                window._quizConsole = [];
                
                // Store original console methods
                var originalConsole = {
                    log: console.log,
                    error: console.error,
                    warn: console.warn,
                    info: console.info
                };
                
                // Override console.log
                console.log = function() {
                    var args = Array.from(arguments);
                    var message = args.map(arg => 
                        typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
                    ).join(' ');
                    
                    window._quizConsole.push({
                        type: 'log',
                        message: message,
                        timestamp: new Date().toISOString()
                    });
                    
                    originalConsole.log.apply(console, args);
                };
                
                // Override console.error
                console.error = function() {
                    var args = Array.from(arguments);
                    var message = args.map(arg => 
                        typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
                    ).join(' ');
                    
                    window._quizConsole.push({
                        type: 'error',
                        message: message,
                        timestamp: new Date().toISOString()
                    });
                    
                    originalConsole.error.apply(console, args);
                };
                
                // Override console.warn
                console.warn = function() {
                    var args = Array.from(arguments);
                    var message = args.map(arg => 
                        typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
                    ).join(' ');
                    
                    window._quizConsole.push({
                        type: 'warn',
                        message: message,
                        timestamp: new Date().toISOString()
                    });
                    
                    originalConsole.warn.apply(console, args);
                };
                
                // Log initialization
                window._quizConsole.push({
                    type: 'info',
                    message: 'Console logging initialized',
                    timestamp: new Date().toISOString()
                });
            }
            """
            
            self.driver.execute_script(js_code)
            
            # Get captured messages
            messages = self.driver.execute_script("return window._quizConsole || [];")
            self.console_messages.extend(messages)
            
            # Save to file
            console_file = self.directories['selenium_logs'] / 'console_messages.json'
            with open(console_file, 'w', encoding='utf-8') as f:
                json.dump(self.console_messages, f, indent=2)
            
            self.logger.info(f"Captured {len(messages)} console messages")
            
        except Exception as e:
            self.log_error("CONSOLE_CAPTURE", f"Failed to capture console: {str(e)}")
    
    def save_selenium_logs(self):
        """Save Selenium logs"""
        try:
            # Try to get browser logs
            try:
                browser_logs = self.driver.get_log('browser')
                if browser_logs:
                    browser_file = self.directories['selenium_logs'] / 'browser.log'
                    with open(browser_file, 'w', encoding='utf-8') as f:
                        for entry in browser_logs:
                            f.write(json.dumps(entry) + '\n')
                    self.logger.info(f"Saved browser logs: {len(browser_logs)} entries")
            except:
                pass
            
            # Try to get driver logs
            try:
                driver_logs = self.driver.get_log('driver')
                if driver_logs:
                    driver_file = self.directories['selenium_logs'] / 'driver.log'
                    with open(driver_file, 'w', encoding='utf-8') as f:
                        for entry in driver_logs:
                            f.write(json.dumps(entry) + '\n')
                    self.logger.info(f"Saved driver logs: {len(driver_logs)} entries")
            except:
                pass
            
        except Exception as e:
            self.log_error("LOG_SAVE", f"Failed to save logs: {str(e)}")
    
    def start_screen_recording(self):
        """Start screen recording"""
        try:
            video_file = self.directories['videos'] / f'recording_{self.test_session_id}.avi'
            self.recorder = ScreenRecorder(video_file)
            
            if self.recorder.start_recording():
                self.logger.info(f"🎥 Screen recording started: {video_file}")
                return True
            return False
            
        except Exception as e:
            self.log_error("RECORDING", f"Failed to start recording: {str(e)}")
            return False
    
    def stop_screen_recording(self):
        """Stop screen recording"""
        if self.recorder:
            self.recorder.stop_recording()
            self.logger.info("🎥 Screen recording stopped")
    
    def initialize_driver(self):
        """Initialize WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-notifications")
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            
            # Enable logging
            chrome_options.add_argument("--enable-logging")
            chrome_options.add_argument("--v=1")
            
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                self.driver = webdriver.Chrome(options=chrome_options)
            
            self.driver.implicitly_wait(10)
            self.driver.set_page_load_timeout(30)
            
            self.logger.info("✅ WebDriver initialized")
            
            # Start screen recording
            self.start_screen_recording()
            
            return True
            
        except Exception as e:
            self.log_error("DRIVER_INIT", f"Failed to initialize: {str(e)}")
            return False
    
    def capture_screenshot(self, step_name):
        """Capture screenshot"""
        try:
            timestamp = datetime.datetime.now().strftime('%H%M%S')
            safe_name = step_name.replace(' ', '_').lower()
            filename = f"{safe_name}_{timestamp}.png"
            filepath = self.directories['screenshots'] / filename
            
            self.driver.save_screenshot(str(filepath))
            
            screenshot_info = {
                'step': step_name,
                'file': filename,
                'timestamp': datetime.datetime.now().isoformat()
            }
            
            self.screenshots_taken.append(screenshot_info)
            self.log_interaction("SCREENSHOT", f"Saved: {filename}")
            
            return filepath
            
        except Exception as e:
            self.log_error("SCREENSHOT", f"Failed: {str(e)}")
            return None
    
    def record_test_step(self, step_id, step_name, step_func):
        """Record a test step"""
        step_start = time.time()
        
        try:
            self.logger.info(f"▶️  Step {step_id}: {step_name}")
            
            result = step_func()
            
            duration = time.time() - step_start
            
            # Capture console messages
            self.capture_console_messages()
            
            # Capture screenshot
            self.capture_screenshot(step_name)
            
            test_result = {
                'step_id': step_id,
                'step_name': step_name,
                'status': 'PASS',
                'duration': round(duration, 2),
                'timestamp': datetime.datetime.now().isoformat()
            }
            
            self.test_results.append(test_result)
            self.logger.info(f"✅ Step {step_id} completed in {duration:.2f}s")
            
            return result
            
        except AssertionError as e:
            duration = time.time() - step_start
            self.log_error("ASSERTION_FAILED", f"Step {step_id}: {str(e)}")
            
            test_result = {
                'step_id': step_id,
                'step_name': step_name,
                'status': 'FAIL',
                'duration': round(duration, 2),
                'error': str(e)
            }
            
            self.test_results.append(test_result)
            self.capture_screenshot(f"{step_name}_FAILED")
            return False
            
        except Exception as e:
            duration = time.time() - step_start
            self.log_error("EXCEPTION", f"Step {step_id}: {str(e)}")
            
            test_result = {
                'step_id': step_id,
                'step_name': step_name,
                'status': 'ERROR',
                'duration': round(duration, 2),
                'error': str(e),
                'traceback': traceback.format_exc()
            }
            
            self.test_results.append(test_result)
            self.capture_screenshot(f"{step_name}_ERROR")
            return False
    
    # ========== TEST STEPS ==========
    
    def step_1_open_quiz(self):
        """Open quiz application"""
        file_path = os.path.abspath("index.html")
        url = f"file:///{file_path}"
        
        self.log_interaction("NAVIGATE", f"Opening {url}")
        self.driver.get(url)
        
        time.sleep(2)
        
        # Verify page loaded
        assert "Quiz" in self.driver.title, f"Title: {self.driver.title}"
        self.log_interaction("VERIFY", f"Page loaded: {self.driver.title}")
        
        return True
    
    def step_2_configure_quiz(self):
        """Configure quiz settings"""
        # Select category
        category_select = self.driver.find_element(By.ID, "category")
        select = Select(category_select)
        select.select_by_visible_text("Programming")
        self.log_interaction("SELECT", "Category: Programming", "Programming")
        
        # Select difficulty
        medium_btn = self.driver.find_element(By.CSS_SELECTOR, ".difficulty-btn[data-level='medium']")
        medium_btn.click()
        self.log_interaction("CLICK", "Difficulty: Medium", "Medium")
        time.sleep(0.5)
        
        # Set questions
        question_slider = self.driver.find_element(By.ID, "question-count")
        self.driver.execute_script("arguments[0].value = '5';", question_slider)
        self.driver.execute_script("arguments[0].dispatchEvent(new Event('input'))", question_slider)
        self.log_interaction("SET", "Questions: 5", "5 questions")
        
        return True
    
    def step_3_start_quiz(self):
        """Start the quiz"""
        start_btn = self.driver.find_element(By.ID, "start-quiz-btn")
        start_btn.click()
        self.log_interaction("CLICK", "Start Quiz", "Start Quiz")
        
        # Wait for quiz screen
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "quiz-screen"))
        )
        
        time.sleep(2)
        
        # Verify quiz started
        question_text = self.driver.find_element(By.ID, "question-text").text
        assert question_text, "Question not loaded"
        self.log_interaction("VERIFY", f"Question: {question_text[:50]}...")
        
        return True
    
    def step_4_verify_timer(self):
        """Verify timer functionality"""
        timer_element = self.driver.find_element(By.ID, "timer")
        initial_time = timer_element.text
        self.log_interaction("VERIFY", f"Timer: {initial_time}", initial_time)
        
        # Wait and check
        time.sleep(2)
        updated_time = timer_element.text
        self.log_interaction("VERIFY", f"Timer: {updated_time}", updated_time)
        
        assert initial_time != updated_time, "Timer not counting"
        
        return True
    
    def step_5_answer_questions(self):
        """Answer all questions"""
        total_questions = 5
        answered = 0
        
        for q_num in range(total_questions):
            # Get current question
            current_q = self.driver.find_element(By.ID, "current-question").text
            self.log_interaction("QUESTION", f"Question {current_q}/{total_questions}")
            
            # Select first option
            options = self.driver.find_elements(By.CLASS_NAME, "option-btn")
            if options:
                options[0].click()
                answered += 1
                self.log_interaction("ANSWER", f"Selected option", "Option 1")
                time.sleep(0.5)
            
            # Check if last question
            next_btn = self.driver.find_element(By.ID, "next-btn")
            btn_text = next_btn.text.lower()
            
            if "finish" in btn_text or q_num == total_questions - 1:
                break
            
            # Next question
            next_btn.click()
            self.log_interaction("NAVIGATE", "Next question")
            time.sleep(1)
        
        self.log_interaction("COMPLETE", f"Answered {answered}/{total_questions} questions")
        return True
    
    def step_6_submit_quiz(self):
        """Submit quiz"""
        submit_btn = self.driver.find_element(By.ID, "submit-quiz-btn")
        submit_btn.click()
        self.log_interaction("CLICK", "Submit Quiz", "Submit")
        
        # Wait for results
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "results-screen"))
        )
        
        time.sleep(3)
        
        # Verify results
        score_element = self.driver.find_element(By.ID, "score-percentage")
        score_text = score_element.text
        self.log_interaction("VERIFY", f"Score: {score_text}", score_text)
        
        assert "%" in score_text, f"Invalid score: {score_text}"
        
        return True
    
    def step_7_verify_results(self):
        """Verify results analysis"""
        elements = [
            ("correct-count", "Correct count"),
            ("incorrect-count", "Incorrect count"),
            ("total-time", "Total time"),
            ("performance-chart", "Performance chart"),
            ("time-chart", "Time chart"),
            ("question-analysis", "Question analysis")
        ]
        
        for elem_id, elem_name in elements:
            element = self.driver.find_element(By.ID, elem_id)
            assert element.is_displayed(), f"{elem_name} not displayed"
            self.log_interaction("VERIFY", elem_name)
        
        # Get results
        correct = self.driver.find_element(By.ID, "correct-count").text
        incorrect = self.driver.find_element(By.ID, "incorrect-count").text
        self.log_interaction("RESULTS", f"Correct: {correct}, Incorrect: {incorrect}")
        
        return True
    
    def step_8_test_responsive(self):
        """Test responsive design"""
        original_size = self.driver.get_window_size()
        
        sizes = [
            (375, 667, "Mobile"),
            (768, 1024, "Tablet"),
            (1366, 768, "Desktop")
        ]
        
        for width, height, name in sizes:
            self.driver.set_window_size(width, height)
            self.log_interaction("RESIZE", f"{name} ({width}x{height})")
            time.sleep(1)
            
            # Verify results visible
            results = self.driver.find_element(By.ID, "results-screen")
            assert results.is_displayed(), f"Not visible on {name}"
            
            self.capture_screenshot(f"responsive_{name}")
        
        # Restore size
        self.driver.set_window_size(original_size['width'], original_size['height'])
        return True
    
    def generate_reports(self):
        """Generate test reports"""
        try:
            # Calculate statistics
            total = len(self.test_results)
            passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
            failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
            errors = sum(1 for r in self.test_results if r['status'] == 'ERROR')
            
            success_rate = (passed / total * 100) if total > 0 else 0
            
            # Generate HTML report
            report_file = self.directories['reports'] / f'report_{self.test_session_id}.html'
            
            html = f'''
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Quiz Test Report - {self.test_session_id}</title>
                <style>
                    body {{ font-family: Arial; margin: 20px; background: #f5f5f5; }}
                    .header {{ background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 30px; border-radius: 10px; }}
                    .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }}
                    .stat-card {{ background: white; padding: 20px; border-radius: 8px; text-align: center; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
                    .steps {{ background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                    .step {{ padding: 10px; margin: 5px 0; border-left: 4px solid #ccc; }}
                    .step.pass {{ border-color: #4CAF50; background: #e8f5e9; }}
                    .step.fail {{ border-color: #F44336; background: #ffebee; }}
                    .step.error {{ border-color: #FF9800; background: #fff3e0; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>📊 Quiz Test Report</h1>
                    <p>Session: {self.test_session_id} | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="stats">
                    <div class="stat-card">
                        <div style="font-size: 2em; font-weight: bold;">{total}</div>
                        <div>Total Steps</div>
                    </div>
                    <div class="stat-card" style="border-top: 4px solid #4CAF50;">
                        <div style="font-size: 2em; font-weight: bold;">{passed}</div>
                        <div>Passed</div>
                    </div>
                    <div class="stat-card" style="border-top: 4px solid #F44336;">
                        <div style="font-size: 2em; font-weight: bold;">{failed}</div>
                        <div>Failed</div>
                    </div>
                    <div class="stat-card">
                        <div style="font-size: 2em; font-weight: bold;">{success_rate:.1f}%</div>
                        <div>Success Rate</div>
                    </div>
                </div>
                
                <div class="steps">
                    <h2>Test Steps</h2>
            '''
            
            # Add test steps
            for result in self.test_results:
                status_class = result['status'].lower()
                html += f'''
                    <div class="step {status_class}">
                        <strong>Step {result['step_id']}: {result['step_name']}</strong>
                        <span style="float: right;">{result['duration']}s</span>
                        <div>Status: <strong>{result['status']}</strong></div>
                '''
                
                if 'error' in result:
                    html += f'<div style="color: #d32f2f;">Error: {result["error"][:100]}</div>'
                
                html += '</div>'
            
            # Add artifacts section
            html += f'''
                </div>
                
                <div class="steps">
                    <h2>Test Artifacts</h2>
                    <ul>
                        <li><strong>Screenshots:</strong> {len(self.screenshots_taken)} files in {self.directories['screenshots']}</li>
                        <li><strong>Screen Recording:</strong> {self.directories['videos'] / f'recording_{self.test_session_id}.avi'}</li>
                        <li><strong>Logs:</strong> {self.directories['logs']}</li>
                        <li><strong>Selenium Logs:</strong> {self.directories['selenium_logs']}</li>
                        <li><strong>Console Messages:</strong> {len(self.console_messages)} captured</li>
                        <li><strong>Interaction Logs:</strong> {len(self.interaction_logs)} entries</li>
                    </ul>
                </div>
            </body>
            </html>
            '''
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(html)
            
            # Generate text summary
            summary_file = self.directories['reports'] / f'summary_{self.test_session_id}.txt'
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("QUIZ TEST EXECUTION SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Session: {self.test_session_id}\n")
                f.write(f"Date: {datetime.datetime.now()}\n")
                f.write(f"Total Steps: {total}\n")
                f.write(f"Passed: {passed}\n")
                f.write(f"Failed: {failed}\n")
                f.write(f"Errors: {errors}\n")
                f.write(f"Success Rate: {success_rate:.1f}%\n\n")
                
                f.write("ARTIFACTS:\n")
                f.write("-" * 40 + "\n")
                f.write(f"Screenshots: {len(self.screenshots_taken)}\n")
                f.write(f"Screen Recording: 1 file\n")
                f.write(f"Console Messages: {len(self.console_messages)}\n")
                f.write(f"Interaction Logs: {len(self.interaction_logs)}\n")
                f.write(f"Errors: {len(self.errors_encountered)}\n")
            
            print(f"\n📄 Report: {report_file}")
            print(f"📝 Summary: {summary_file}")
            print(f"📸 Screenshots: {self.directories['screenshots']}")
            print(f"🎥 Video: {self.directories['videos'] / f'recording_{self.test_session_id}.avi'}")
            print(f"📋 Logs: {self.directories['logs']}")
            print(f"🔧 Selenium Logs: {self.directories['selenium_logs']}")
            
            return True
            
        except Exception as e:
            self.log_error("REPORT", f"Failed to generate reports: {str(e)}")
            return False
    
    def run_tests(self):
        """Run all tests"""
        print("\n" + "="*60)
        print("🚀 QUIZ TEST AUTOMATION")
        print("="*60)
        
        if not self.initialize_driver():
            print("❌ Failed to initialize")
            return False
        
        try:
            # Define test steps
            steps = [
                (1, "Open Quiz", self.step_1_open_quiz),
                (2, "Configure Quiz", self.step_2_configure_quiz),
                (3, "Start Quiz", self.step_3_start_quiz),
                (4, "Verify Timer", self.step_4_verify_timer),
                (5, "Answer Questions", self.step_5_answer_questions),
                (6, "Submit Quiz", self.step_6_submit_quiz),
                (7, "Verify Results", self.step_7_verify_results),
                (8, "Test Responsive", self.step_8_test_responsive)
            ]
            
            # Run steps
            print("\n▶️  Running tests...\n")
            for step_id, step_name, step_func in steps:
                self.record_test_step(step_id, step_name, step_func)
                time.sleep(1)
            
            # Save logs
            self.save_selenium_logs()
            
            # Generate reports
            self.generate_reports()
            
            # Calculate results
            passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
            total = len(self.test_results)
            
            print(f"\n{'='*60}")
            if passed == total:
                print("✅ ALL TESTS PASSED!")
            else:
                print(f"⚠️  {passed}/{total} tests passed")
            
            print(f"\n📁 Check 'test_results/' folder for all artifacts")
            
            return passed == total
            
        except Exception as e:
            print(f"\n❌ Test execution failed: {e}")
            traceback.print_exc()
            return False
            
        finally:
            # Cleanup
            self.stop_screen_recording()
            if self.driver:
                try:
                    self.driver.quit()
                    print("✅ Browser closed")
                except:
                    pass

def main():
    """Main function"""
    print("\n🎯 QuizMaster Pro Test Automation")
    print("   Complete with screenshots, recording, and logs\n")
    
    print("This will:")
    print("1. 🖥️  Open the quiz application")
    print("2. ⏱️  Test timer functionality")
    print("3. ❓ Answer all questions")
    print("4. 📊 Verify results and charts")
    print("5. 📸 Capture screenshots and video")
    print("6. 📄 Generate comprehensive reports\n")
    
    try:
        input("Press Enter to start (will take ~60 seconds)...\n")
        
        tester = QuizTestAutomation()
        success = tester.run_tests()
        
        if success:
            print("\n🎉 TEST COMPLETE - All requirements met!")
        else:
            print("\n⚠️  Some tests failed - Check logs for details")
        
        input("\nPress Enter to exit...")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Test interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()