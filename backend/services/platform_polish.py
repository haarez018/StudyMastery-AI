from datetime import datetime
import json

class PlatformPolish:
    """Platform improvements and polish"""
    
    @staticmethod
    def get_user_preferences(user_id: int) -> dict:
        """Get user preferences for personalization"""
        
        return {
            "theme": "dark",
            "notifications_enabled": True,
            "sound_enabled": True,
            "language": "english",
            "daily_goal_minutes": 30,
            "preferred_time": "morning",
        }
    
    @staticmethod
    def format_time_spent(seconds: int) -> str:
        """Format time in human-readable format"""
        
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes}m"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"
    
    @staticmethod
    def get_user_onboarding_status(user_id: int) -> dict:
        """Check user onboarding completion"""
        
        return {
            "completed_steps": [
                "account_created",
                "interests_selected",
                "first_document_uploaded",
            ],
            "remaining_steps": [
                "complete_first_simulation",
                "view_career_guidance",
            ],
            "onboarding_percentage": 60,
            "next_step": "Complete your first skill simulation",
        }
    
    @staticmethod
    def get_navigation_menu() -> dict:
        """Get main navigation structure"""
        
        return {
            "main_menu": [
                {
                    "name": "Dashboard",
                    "icon": "📊",
                    "route": "/dashboard",
                    "active": True,
                },
                {
                    "name": "Learn",
                    "icon": "📚",
                    "route": "/study",
                    "submenu": [
                        {"name": "My Pathway", "route": "/study/pathway"},
                        {"name": "Simulations", "route": "/study/simulations"},
                        {"name": "Problems", "route": "/study/problems"},
                    ]
                },
                {
                    "name": "Career",
                    "icon": "🎯",
                    "route": "/career",
                    "submenu": [
                        {"name": "Explore Careers", "route": "/career/explore"},
                        {"name": "Learning Path", "route": "/career/path"},
                    ]
                },
                {
                    "name": "Analytics",
                    "icon": "📈",
                    "route": "/analytics",
                },
                {
                    "name": "Achievements",
                    "icon": "🏆",
                    "route": "/achievements",
                },
                {
                    "name": "Settings",
                    "icon": "⚙️",
                    "route": "/settings",
                },
            ]
        }
    
    @staticmethod
    def get_empty_state_message(section: str) -> dict:
        """Get friendly empty state message"""
        
        messages = {
            "no_concepts": {
                "title": "No Concepts Yet",
                "message": "Upload a document to extract concepts and start learning!",
                "action": "Upload Document",
                "icon": "📄",
            },
            "no_achievements": {
                "title": "No Achievements Yet",
                "message": "Start learning to unlock achievements!",
                "action": "Start Studying",
                "icon": "🏆",
            },
            "no_simulations": {
                "title": "No Simulations Yet",
                "message": "Complete some learning to unlock interactive simulations!",
                "action": "Learn More",
                "icon": "🎮",
            },
        }
        
        return messages.get(section, {
            "title": "Get Started",
            "message": "Start your learning journey!",
            "action": "Begin",
            "icon": "🚀",
        })
    
    @staticmethod
    def get_loading_message() -> dict:
        """Get friendly loading messages"""
        
        messages = [
            "🧠 Teaching the AI about your learning style...",
            "📊 Analyzing your progress...",
            "🎯 Generating your personalized pathway...",
            "💡 Creating a custom simulation...",
            "🚀 Preparing your next challenge...",
        ]
        
        import random
        return {
            "message": random.choice(messages),
            "show_spinner": True,
        }
    
    @staticmethod
    def get_error_handling(error_code: str) -> dict:
        """Get user-friendly error messages"""
        
        errors = {
            "no_content": {
                "title": "No Content",
                "message": "This content is not available right now.",
                "action": "Go Back",
                "severity": "info",
            },
            "network_error": {
                "title": "Connection Issue",
                "message": "Check your internet connection and try again.",
                "action": "Retry",
                "severity": "error",
            },
            "permission_denied": {
                "title": "Access Denied",
                "message": "You don't have permission to access this content.",
                "action": "Go Home",
                "severity": "error",
            },
            "server_error": {
                "title": "Oops! Something went wrong",
                "message": "Our team is working on it. Try again later.",
                "action": "Report Issue",
                "severity": "error",
            },
        }
        
        return errors.get(error_code, {
            "title": "Error",
            "message": "Something went wrong.",
            "action": "Try Again",
            "severity": "error",
        })
    
    @staticmethod
    def get_success_message(action: str) -> dict:
        """Get success confirmation messages"""
        
        messages = {
            "upload_success": {
                "title": "Upload Successful!",
                "message": "Your document has been processed.",
                "show_confetti": True,
            },
            "concept_learned": {
                "title": "Concept Mastered!",
                "message": "Great job! You've mastered this concept.",
                "show_confetti": True,
            },
            "project_submitted": {
                "title": "Project Submitted!",
                "message": "Your project is under review.",
                "show_confetti": False,
            },
        }
        
        return messages.get(action, {
            "title": "Success!",
            "message": "Action completed successfully.",
            "show_confetti": False,
        })
    
    @staticmethod
    def get_performance_metrics_display(metrics: dict) -> dict:
        """Format metrics for display"""
        
        return {
            "accuracy": {
                "value": f"{metrics.get('accuracy', 0):.1f}%",
                "label": "Accuracy",
                "color": "green" if metrics.get('accuracy', 0) >= 70 else "orange" if metrics.get('accuracy', 0) >= 50 else "red",
            },
            "streak": {
                "value": metrics.get('streak', 0),
                "label": "Current Streak",
                "icon": "🔥",
            },
            "level": {
                "value": metrics.get('level', 1),
                "label": "Level",
                "icon": "⭐",
            },
            "points": {
                "value": metrics.get('points', 0),
                "label": "Points",
                "icon": "💎",
            },
        }
    
    @staticmethod
    def get_responsive_breakpoints() -> dict:
        """Get responsive design breakpoints"""
        
        return {
            "mobile": {
                "max_width": 480,
                "layout": "single_column",
                "font_size_base": 14,
            },
            "tablet": {
                "min_width": 481,
                "max_width": 768,
                "layout": "two_column",
                "font_size_base": 15,
            },
            "desktop": {
                "min_width": 769,
                "layout": "multi_column",
                "font_size_base": 16,
            },
        }
    
    @staticmethod
    def get_color_scheme() -> dict:
        """Get application color scheme"""
        
        return {
            "primary": "#3B82F6",  # Blue
            "secondary": "#8B5CF6",  # Purple
            "success": "#10B981",  # Green
            "warning": "#F59E0B",  # Amber
            "error": "#EF4444",  # Red
            "background": "#0F172A",  # Dark blue
            "surface": "#1E293B",  # Slightly lighter
            "text": "#F1F5F9",  # Light text
        }
    
    @staticmethod
    def get_animation_settings() -> dict:
        """Get animation and transition settings"""
        
        return {
            "transitions": {
                "fast": "150ms ease",
                "normal": "300ms ease",
                "slow": "500ms ease",
            },
            "animations": {
                "fade_in": "fadeIn 300ms ease",
                "slide_up": "slideUp 300ms ease",
                "scale": "scale 300ms ease",
            },
            "disable_animations_on_mobile": True,
        }