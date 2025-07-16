"""
Background service for continuous monitoring and updates
"""
import threading
import time
from .scraper_service import ScraperService
from .ai_service import AIService
from .database import DatabaseManager
from .config import Config

class BackgroundService:
    def __init__(self):
        self.scraper = ScraperService()
        self.ai_service = AIService()
        self.db_manager = DatabaseManager()
        self.running = False
        self.update_interval = Config.UPDATE_INTERVAL_SECONDS
    
    def update_circulars(self):
        """Update circulars from all sources"""
        print("Starting circular update process...")
        
        try:
            # Scrape all sources
            circulars = self.scraper.scrape_all_sources()
            
            new_count = 0
            for circular in circulars:
                try:
                    # Process with PRD-compliant AI service
                    processed_result = self.ai_service.process_circular_for_navi(circular)
                
                    if processed_result is None:
                        # Skip irrelevant circulars
                        print(f"Skipped irrelevant circular: {circular['title'][:50]}...")
                        continue
                
                    enhanced_circular = processed_result['circular']
                    action_items = processed_result['action_items']
                
                    # Save enhanced circular to database
                    circular_id = self.db_manager.save_enhanced_circular(enhanced_circular)
                
                    if circular_id:
                        new_count += 1
                        print(f"Saved new circular: {circular['title'][:50]}... (Relevance: {processed_result['relevance_score']})")
                    
                        # Save associated action items
                        for action_item in action_items:
                            action_item['circular_id'] = circular_id
                            self.db_manager.save_action_item(action_item)
                    
                        print(f"  → Generated {len(action_items)} action items")
                    
                except Exception as e:
                    print(f"Error processing circular: {e}")
                    continue
            
            print(f"Update complete. Added {new_count} new circulars.")
            return new_count
            
        except Exception as e:
            print(f"Error in update_circulars: {e}")
            return 0
    
    def background_updater(self):
        """Background task to update circulars periodically"""
        print("Background updater started")
        self.running = True
        
        while self.running:
            try:
                print("Running scheduled update...")
                self.update_circulars()
                print(f"Scheduled update completed. Sleeping for {Config.UPDATE_INTERVAL_HOURS} hours...")
                
                # Sleep for configured interval
                for _ in range(self.update_interval):
                    if not self.running:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                print(f"Error in background updater: {e}")
                time.sleep(300)  # Sleep 5 minutes on error
    
    def start_background_service(self):
        """Start the background service in a separate thread"""
        if not self.running:
            updater_thread = threading.Thread(target=self.background_updater, daemon=True)
            updater_thread.start()
            print("Background service started")
            return updater_thread
        else:
            print("Background service already running")
            return None
    
    def stop_background_service(self):
        """Stop the background service"""
        self.running = False
        print("Background service stopped")
