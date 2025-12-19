"""
Analytics & Productivity Tracking System
Track usage patterns, command statistics, and productivity metrics
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List
from collections import Counter, defaultdict


class AnalyticsTracker:
    """Track and analyze user activity"""
    
    def __init__(self):
        self.analytics_file = 'analytics.json'
        self.data = self._load_data()
    
    def _load_data(self) -> Dict:
        """Load analytics data"""
        default_data = {
            'commands': [],  # List of all commands with timestamps
            'statistics': {
                'total_commands': 0,
                'total_files': 0,
                'total_sessions': 0,
                'total_time_minutes': 0,
            },
            'most_used': {},  # Command frequencies
            'daily_usage': {},  # Usage by day
            'hourly_usage': {},  # Usage by hour
            'command_success_rate': {},  # Success rate by command type
            'session_history': []  # Session records
        }
        
        try:
            if os.path.exists(self.analytics_file):
                with open(self.analytics_file, 'r') as f:
                    loaded = json.load(f)
                    default_data.update(loaded)
        except:
            pass
        
        return default_data
    
    def save_data(self):
        """Save analytics data"""
        try:
            with open(self.analytics_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Error saving analytics: {e}")
    
    def log_command(self, command: str, success: bool = True, duration: float = 0):
        """Log a command execution"""
        entry = {
            'command': command,
            'timestamp': datetime.now().isoformat(),
            'success': success,
            'duration': duration,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'hour': datetime.now().hour
        }
        
        self.data['commands'].append(entry)
        self.data['statistics']['total_commands'] += 1
        
        # Update most used
        command_type = self._get_command_type(command)
        self.data['most_used'][command_type] = self.data['most_used'].get(command_type, 0) + 1
        
        # Update daily usage
        date = entry['date']
        self.data['daily_usage'][date] = self.data['daily_usage'].get(date, 0) + 1
        
        # Update hourly usage
        hour = str(entry['hour'])
        self.data['hourly_usage'][hour] = self.data['hourly_usage'].get(hour, 0) + 1
        
        # Update success rate
        if command_type not in self.data['command_success_rate']:
            self.data['command_success_rate'][command_type] = {'success': 0, 'total': 0}
        
        self.data['command_success_rate'][command_type]['total'] += 1
        if success:
            self.data['command_success_rate'][command_type]['success'] += 1
        
        self.save_data()
    
    def log_file_attachment(self, filename: str):
        """Log file attachment"""
        self.data['statistics']['total_files'] += 1
        self.save_data()
    
    def start_session(self) -> str:
        """Start a new session"""
        session_id = datetime.now().isoformat()
        session = {
            'id': session_id,
            'start': session_id,
            'end': None,
            'commands': 0,
            'files': 0
        }
        self.data['session_history'].append(session)
        self.data['statistics']['total_sessions'] += 1
        self.save_data()
        return session_id
    
    def end_session(self, session_id: str):
        """End current session"""
        for session in self.data['session_history']:
            if session['id'] == session_id:
                session['end'] = datetime.now().isoformat()
                
                # Calculate duration
                start = datetime.fromisoformat(session['start'])
                end = datetime.fromisoformat(session['end'])
                duration_minutes = (end - start).total_seconds() / 60
                session['duration_minutes'] = duration_minutes
                
                self.data['statistics']['total_time_minutes'] += duration_minutes
                break
        
        self.save_data()
    
    def _get_command_type(self, command: str) -> str:
        """Categorize command"""
        command_lower = command.lower()
        
        if any(word in command_lower for word in ['open', 'launch', 'start']):
            return 'open_app'
        elif any(word in command_lower for word in ['go to', 'navigate', 'visit']):
            return 'navigation'
        elif any(word in command_lower for word in ['send', 'message', 'dm', 'chat']):
            return 'messaging'
        elif any(word in command_lower for word in ['email', 'mail']):
            return 'email'
        elif any(word in command_lower for word in ['screenshot', 'capture']):
            return 'screenshot'
        elif any(word in command_lower for word in ['search', 'find', 'look for']):
            return 'search'
        elif any(word in command_lower for word in ['read', 'analyze', 'check']):
            return 'analysis'
        elif any(word in command_lower for word in ['what', 'how', 'why', 'when']):
            return 'question'
        else:
            return 'other'
    
    def get_statistics(self) -> Dict:
        """Get current statistics"""
        stats = self.data['statistics'].copy()
        
        # Calculate averages
        if stats['total_sessions'] > 0:
            stats['avg_commands_per_session'] = stats['total_commands'] / stats['total_sessions']
            stats['avg_session_duration'] = stats['total_time_minutes'] / stats['total_sessions']
        else:
            stats['avg_commands_per_session'] = 0
            stats['avg_session_duration'] = 0
        
        return stats
    
    def get_most_used_commands(self, limit: int = 10) -> List[tuple]:
        """Get most used command types"""
        return sorted(self.data['most_used'].items(), key=lambda x: x[1], reverse=True)[:limit]
    
    def get_daily_usage(self, days: int = 7) -> Dict:
        """Get usage for last N days"""
        today = datetime.now().date()
        usage = {}
        
        for i in range(days):
            date = (today - timedelta(days=i)).strftime('%Y-%m-%d')
            usage[date] = self.data['daily_usage'].get(date, 0)
        
        return dict(sorted(usage.items()))
    
    def get_hourly_usage(self) -> Dict:
        """Get usage by hour of day"""
        return {int(k): v for k, v in sorted(self.data['hourly_usage'].items())}
    
    def get_success_rates(self) -> Dict:
        """Get success rates by command type"""
        rates = {}
        for cmd_type, stats in self.data['command_success_rate'].items():
            if stats['total'] > 0:
                rates[cmd_type] = {
                    'rate': (stats['success'] / stats['total']) * 100,
                    'total': stats['total']
                }
        return rates
    
    def get_peak_hours(self, top_n: int = 3) -> List[int]:
        """Get peak usage hours"""
        hourly = self.get_hourly_usage()
        sorted_hours = sorted(hourly.items(), key=lambda x: x[1], reverse=True)
        return [hour for hour, count in sorted_hours[:top_n]]
    
    def get_productivity_score(self) -> int:
        """Calculate productivity score (0-100)"""
        stats = self.get_statistics()
        
        # Factors:
        # 1. Commands per session (more is better)
        # 2. Success rate (higher is better)
        # 3. Consistency (regular usage is better)
        
        score = 0
        
        # Commands per session (max 40 points)
        avg_commands = stats.get('avg_commands_per_session', 0)
        score += min(40, avg_commands * 2)
        
        # Overall success rate (max 40 points)
        success_rates = self.get_success_rates()
        if success_rates:
            avg_success = sum(r['rate'] for r in success_rates.values()) / len(success_rates)
            score += (avg_success / 100) * 40
        else:
            score += 30  # Default if no data
        
        # Consistency - regular usage (max 20 points)
        daily_usage = self.get_daily_usage(7)
        active_days = sum(1 for count in daily_usage.values() if count > 0)
        score += (active_days / 7) * 20
        
        return int(score)
    
    def get_insights(self) -> List[str]:
        """Generate usage insights"""
        insights = []
        
        stats = self.get_statistics()
        most_used = self.get_most_used_commands(3)
        peak_hours = self.get_peak_hours(3)
        daily = self.get_daily_usage(7)
        
        # Total commands insight
        total = stats['total_commands']
        if total > 0:
            insights.append(f"📊 You've executed {total} commands total")
        
        # Most used command type
        if most_used:
            top_cmd, top_count = most_used[0]
            insights.append(f"⭐ Most used: {top_cmd.replace('_', ' ').title()} ({top_count} times)")
        
        # Peak usage time
        if peak_hours:
            peak_hour = peak_hours[0]
            period = 'morning' if peak_hour < 12 else 'afternoon' if peak_hour < 18 else 'evening'
            insights.append(f"⏰ Peak usage: {peak_hour}:00 ({period})")
        
        # Recent activity
        today = datetime.now().strftime('%Y-%m-%d')
        today_count = daily.get(today, 0)
        if today_count > 0:
            insights.append(f"📅 Today: {today_count} commands")
        
        # Productivity score
        score = self.get_productivity_score()
        if score >= 80:
            insights.append(f"🏆 Productivity: Excellent ({score}/100)")
        elif score >= 60:
            insights.append(f"✨ Productivity: Good ({score}/100)")
        elif score >= 40:
            insights.append(f"👍 Productivity: Fair ({score}/100)")
        else:
            insights.append(f"📈 Productivity: Building up ({score}/100)")
        
        # Session stats
        if stats['total_sessions'] > 0:
            avg_duration = stats['avg_session_duration']
            insights.append(f"⏱️ Avg session: {avg_duration:.1f} minutes")
        
        return insights
    
    def export_to_csv(self, filepath: str = 'analytics_export.csv') -> bool:
        """Export analytics to CSV"""
        try:
            import csv
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write commands
                writer.writerow(['Timestamp', 'Command', 'Success', 'Duration', 'Type'])
                for cmd in self.data['commands']:
                    writer.writerow([
                        cmd['timestamp'],
                        cmd['command'],
                        cmd['success'],
                        cmd.get('duration', 0),
                        self._get_command_type(cmd['command'])
                    ])
            
            return True
        except Exception as e:
            print(f"Export error: {e}")
            return False
    
    def clear_old_data(self, days: int = 30):
        """Clear data older than N days"""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        # Filter commands
        self.data['commands'] = [
            cmd for cmd in self.data['commands']
            if cmd['timestamp'] > cutoff
        ]
        
        # Recalculate statistics
        self._recalculate_statistics()
        
        self.save_data()
    
    def _recalculate_statistics(self):
        """Recalculate all statistics from command history"""
        self.data['most_used'] = {}
        self.data['daily_usage'] = {}
        self.data['hourly_usage'] = {}
        self.data['command_success_rate'] = {}
        
        for cmd in self.data['commands']:
            cmd_type = self._get_command_type(cmd['command'])
            
            # Most used
            self.data['most_used'][cmd_type] = self.data['most_used'].get(cmd_type, 0) + 1
            
            # Daily usage
            date = cmd['date']
            self.data['daily_usage'][date] = self.data['daily_usage'].get(date, 0) + 1
            
            # Hourly usage
            hour = str(cmd['hour'])
            self.data['hourly_usage'][hour] = self.data['hourly_usage'].get(hour, 0) + 1
            
            # Success rate
            if cmd_type not in self.data['command_success_rate']:
                self.data['command_success_rate'][cmd_type] = {'success': 0, 'total': 0}
            
            self.data['command_success_rate'][cmd_type]['total'] += 1
            if cmd['success']:
                self.data['command_success_rate'][cmd_type]['success'] += 1


# Global instance
_analytics = None

def get_analytics() -> AnalyticsTracker:
    """Get analytics tracker singleton"""
    global _analytics
    if _analytics is None:
        _analytics = AnalyticsTracker()
    return _analytics
