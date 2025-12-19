"""
Intelligent Task Planner
Breaks down complex user requests into actionable steps with dependency management
"""

import logging
import re
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class TaskPlanner:
    """Intelligently breaks down and plans complex tasks"""
    
    def __init__(self):
        self.task_patterns = self._init_patterns()
    
    def _init_patterns(self) -> Dict:
        """Initialize task detection patterns"""
        return {
            "file_organization": [
                r"organize|sort|clean up|arrange",
                r"files?|folders?|desktop|documents"
            ],
            "search_and_process": [
                r"find|search|locate",
                r"(and then|then|and)\s+(open|delete|move|copy|run)"
            ],
            "multi_app": [
                r"open.+and\s+open",
                r"start.+and\s+start"
            ],
            "data_collection": [
                r"get|collect|gather|list",
                r"all|every"
            ],
            "automation": [
                r"automate|automatically",
                r"every|whenever"
            ]
        }
    
    def plan_task(self, user_request: str) -> Dict:
        """
        Analyze user request and create an execution plan
        
        Returns:
            Dict with:
                - task_type: Type of task identified
                - steps: List of steps to execute
                - dependencies: Step dependencies
                - priority: Task priority (high/medium/low)
                - estimated_time: Estimated execution time
        """
        request_lower = user_request.lower()
        
        # Detect task type
        task_type = self._detect_task_type(request_lower)
        
        # Break into steps
        steps = self._break_into_steps(user_request, task_type)
        
        # Analyze dependencies
        dependencies = self._analyze_dependencies(steps)
        
        # Determine priority
        priority = self._determine_priority(request_lower, task_type)
        
        # Estimate time
        estimated_time = self._estimate_time(steps)
        
        logger.info(f"📋 Task Plan: {task_type} | {len(steps)} steps | Priority: {priority}")
        
        return {
            "task_type": task_type,
            "steps": steps,
            "dependencies": dependencies,
            "priority": priority,
            "estimated_time": estimated_time,
            "original_request": user_request
        }
    
    def _detect_task_type(self, request: str) -> str:
        """Detect the type of task"""
        
        # File operations
        if any(word in request for word in ["create", "write", "save"]) and "file" in request:
            return "file_creation"
        
        if any(word in request for word in ["delete", "remove"]) and any(word in request for word in ["file", "folder"]):
            return "file_deletion"
        
        if "organize" in request or "sort" in request:
            return "file_organization"
        
        # System operations
        if "process" in request and any(word in request for word in ["kill", "stop", "end"]):
            return "process_management"
        
        if any(word in request for word in ["shutdown", "restart", "sleep"]):
            return "power_management"
        
        # Information gathering
        if any(word in request for word in ["system", "info", "status", "check"]):
            return "system_monitoring"
        
        if "list" in request or "show" in request:
            return "information_query"
        
        # Web/app operations
        if "open" in request and ("and" in request or "then" in request):
            return "multi_step_navigation"
        
        if "search" in request and "for" in request:
            return "search_operation"
        
        # OSINT
        if any(word in request for word in ["find", "search", "locate"]) and any(word in request for word in ["person", "user", "profile", "social"]):
            return "osint_search"
        
        # Default
        return "general_task"
    
    def _break_into_steps(self, request: str, task_type: str) -> List[Dict]:
        """Break request into atomic steps"""
        steps = []
        
        if task_type == "file_organization":
            steps = self._plan_file_organization(request)
        elif task_type == "multi_step_navigation":
            steps = self._plan_navigation(request)
        elif task_type == "search_operation":
            steps = self._plan_search(request)
        elif task_type == "process_management":
            steps = self._plan_process_management(request)
        elif task_type == "system_monitoring":
            steps = self._plan_system_monitoring(request)
        else:
            # Default: try to parse as single command
            steps = [{"action": "execute_goal", "params": {"goal": request}, "description": request}]
        
        # Add step IDs
        for i, step in enumerate(steps):
            step["id"] = i + 1
        
        return steps
    
    def _plan_file_organization(self, request: str) -> List[Dict]:
        """Plan file organization task"""
        steps = []
        
        # Extract target location
        location_match = re.search(r"(desktop|downloads|documents|pictures|folder)\s*(\S+)?", request.lower())
        location = "desktop"
        if location_match:
            location = location_match.group(1)
        
        # Steps for organization
        steps.append({
            "action": "list_directory",
            "params": {"path": f"C:\\Users\\Public\\{location.capitalize()}"},
            "description": f"List all files in {location}"
        })
        
        # Identify what to organize
        if "image" in request.lower() or "photo" in request.lower():
            steps.append({
                "action": "search_files",
                "params": {"query": f"*.jpg|*.png|*.jpeg {location}"},
                "description": "Find all image files"
            })
            steps.append({
                "action": "execute_goal",
                "params": {"goal": f"move all images from {location} to pictures folder"},
                "description": "Move images to Pictures folder"
            })
        elif "document" in request.lower():
            steps.append({
                "action": "search_files",
                "params": {"query": f"*.pdf|*.docx|*.txt {location}"},
                "description": "Find all documents"
            })
            steps.append({
                "action": "execute_goal",
                "params": {"goal": f"move all documents from {location} to documents folder"},
                "description": "Move documents to Documents folder"
            })
        
        return steps
    
    def _plan_navigation(self, request: str) -> List[Dict]:
        """Plan multi-step navigation"""
        steps = []
        
        # Split by "and" or "then"
        parts = re.split(r'\s+and\s+|\s+then\s+', request.lower())
        
        for part in parts:
            if "open" in part:
                app_match = re.search(r"open\s+(\w+)", part)
                if app_match:
                    app = app_match.group(1)
                    steps.append({
                        "action": "open_app",
                        "params": {"app_name": app},
                        "description": f"Open {app}"
                    })
            
            elif "search" in part:
                query_match = re.search(r"search\s+(?:for\s+)?(.+)", part)
                if query_match:
                    query = query_match.group(1).strip()
                    steps.append({
                        "action": "web_search",
                        "params": {"query": query},
                        "description": f"Search for {query}"
                    })
            
            elif "go to" in part or "navigate" in part:
                url_match = re.search(r"(?:go to|navigate to)\s+(\S+)", part)
                if url_match:
                    url = url_match.group(1)
                    if not url.startswith("http"):
                        url = f"https://{url}"
                    steps.append({
                        "action": "execute_goal",
                        "params": {"goal": f"navigate to {url}"},
                        "description": f"Navigate to {url}"
                    })
        
        return steps
    
    def _plan_search(self, request: str) -> List[Dict]:
        """Plan search operation"""
        steps = []
        
        # Extract search query
        query_match = re.search(r"search\s+(?:for\s+)?(.+?)(?:\s+and|\s+then|$)", request.lower())
        if query_match:
            query = query_match.group(1).strip()
            
            steps.append({
                "action": "web_search",
                "params": {"query": query},
                "description": f"Search for {query}"
            })
            
            # Check if there's a follow-up action
            if "open" in request.lower() and "result" in request.lower():
                steps.append({
                    "action": "execute_goal",
                    "params": {"goal": "open first search result"},
                    "description": "Open first result"
                })
        
        return steps
    
    def _plan_process_management(self, request: str) -> List[Dict]:
        """Plan process management task"""
        steps = []
        
        if "list" in request.lower() or "show" in request.lower():
            steps.append({
                "action": "list_processes",
                "params": {},
                "description": "List all running processes"
            })
        
        if "kill" in request.lower() or "stop" in request.lower():
            process_match = re.search(r"(?:kill|stop|end)\s+(\w+)", request.lower())
            if process_match:
                process_name = process_match.group(1)
                steps.append({
                    "action": "kill_process",
                    "params": {"name": process_name},
                    "description": f"Kill {process_name} process"
                })
        
        return steps
    
    def _plan_system_monitoring(self, request: str) -> List[Dict]:
        """Plan system monitoring task"""
        steps = []
        
        steps.append({
            "action": "system_info",
            "params": {},
            "description": "Get system information"
        })
        
        if "process" in request.lower():
            steps.append({
                "action": "list_processes",
                "params": {},
                "description": "List running processes"
            })
        
        if "network" in request.lower():
            steps.append({
                "action": "network_info",
                "params": {},
                "description": "Get network information"
            })
        
        return steps
    
    def _analyze_dependencies(self, steps: List[Dict]) -> Dict:
        """Analyze dependencies between steps"""
        dependencies = {}
        
        for i, step in enumerate(steps):
            deps = []
            
            # File operations depend on list/search
            if step["action"] in ["move_file", "copy_file", "delete_file"]:
                for j, prev_step in enumerate(steps[:i]):
                    if prev_step["action"] in ["list_directory", "search_files"]:
                        deps.append(j + 1)
            
            # Navigation depends on app being open
            if step["action"] == "execute_goal" and "navigate" in step.get("description", ""):
                for j, prev_step in enumerate(steps[:i]):
                    if prev_step["action"] == "open_app":
                        deps.append(j + 1)
            
            if deps:
                dependencies[i + 1] = deps
        
        return dependencies
    
    def _determine_priority(self, request: str, task_type: str) -> str:
        """Determine task priority"""
        
        # High priority keywords
        if any(word in request for word in ["urgent", "now", "immediately", "asap", "critical"]):
            return "high"
        
        # System-critical operations
        if task_type in ["power_management", "process_management"]:
            return "high"
        
        # Information queries
        if task_type in ["system_monitoring", "information_query"]:
            return "medium"
        
        # File operations
        if task_type in ["file_organization", "file_creation"]:
            return "low"
        
        return "medium"
    
    def _estimate_time(self, steps: List[Dict]) -> int:
        """Estimate execution time in seconds"""
        time_estimates = {
            "open_app": 5,
            "list_directory": 2,
            "list_processes": 3,
            "search_files": 5,
            "web_search": 8,
            "execute_goal": 15,
            "system_info": 2,
            "kill_process": 3,
            "move_file": 2,
            "copy_file": 3,
            "delete_file": 1
        }
        
        total = sum(time_estimates.get(step.get("action", ""), 5) for step in steps)
        return total
    
    def format_plan(self, plan: Dict) -> str:
        """Format plan as readable text"""
        output = f"**Task Plan:** {plan['task_type']}\n"
        output += f"**Priority:** {plan['priority']} | **Est. Time:** {plan['estimated_time']}s\n\n"
        output += "**Steps:**\n"
        
        for step in plan['steps']:
            step_id = step['id']
            desc = step['description']
            deps = plan['dependencies'].get(step_id, [])
            
            dep_str = f" (depends on: {', '.join(map(str, deps))})" if deps else ""
            output += f"{step_id}. {desc}{dep_str}\n"
        
        return output


# Global instance
task_planner = TaskPlanner()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test cases
    test_requests = [
        "organize my desktop - move all images to pictures folder",
        "open chrome and search for python tutorials",
        "show system info and list all processes",
        "kill chrome process",
        "find user avenger_yousuf online"
    ]
    
    for request in test_requests:
        print(f"\n{'='*60}")
        print(f"Request: {request}")
        print('='*60)
        plan = task_planner.plan_task(request)
        print(task_planner.format_plan(plan))
