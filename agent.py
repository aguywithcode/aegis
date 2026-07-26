import json
import sqlite3
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

DEFAULT_MODEL = "mistral-nemo:12b-instruct-2407-q4_K_M"

def create_internal_ticket(caller_name: str, department: str, issue_type: str, location: str, priority: str, summary: str):
    conn = sqlite3.connect('aegis.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tickets (caller_name, department, issue_type, location, priority, summary)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (caller_name, department, issue_type, location, priority, summary))
    ticket_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return json.dumps({"status": "success", "ticket_id": ticket_id, "priority": priority})

def dispatch_on_call_staff(department: str):
    conn = sqlite3.connect('aegis.db')
    cursor = conn.cursor()
    cursor.execute('SELECT staff_name, phone FROM on_call WHERE department = ?', (department,))
    row = cursor.fetchone()
    if row:
        cursor.execute('UPDATE on_call SET status = "DISPATCHED" WHERE department = ?', (department,))
        conn.commit()
    conn.close()
    
    if row:
        return json.dumps({"dispatched": True, "staff_name": row[0], "phone": row[1]})
    return json.dumps({"dispatched": False, "error": "Department not found"})

def update_ticket_status(ticket_id: int, status: str, assigned_to: str = "Unassigned", resolution_notes: str = ""):
    conn = sqlite3.connect('aegis.db')
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tickets
        SET status = ?, assigned_to = ?, resolution_notes = ?
        WHERE id = ?
    ''', (status, assigned_to, resolution_notes, ticket_id))
    rows = cursor.rowcount
    conn.commit()
    conn.close()
    if rows > 0:
        return json.dumps({"status": "success", "ticket_id": ticket_id, "new_status": status, "assigned_to": assigned_to})
    return json.dumps({"status": "error", "message": f"Ticket #{ticket_id} not found"})

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_internal_ticket",
            "description": "Logs an IT, Facilities, or Security support ticket in the local database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "caller_name": {"type": "string", "default": "Employee"},
                    "department": {"type": "string"},
                    "issue_type": {"type": "string", "description": "IT, Facilities, or Security"},
                    "location": {"type": "string", "description": "Room or office location, e.g. Server Room B"},
                    "priority": {"type": "string", "enum": ["Low", "Medium", "High", "CRITICAL"]},
                    "summary": {"type": "string", "description": "Short problem description"}
                },
                "required": ["issue_type", "location", "priority", "summary"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "dispatch_on_call_staff",
            "description": "Alerts and dispatches on-call staff for High or CRITICAL priority issues.",
            "parameters": {
                "type": "object",
                "properties": {
                    "department": {"type": "string", "description": "Facilities, IT Helpdesk, or Security"}
                },
                "required": ["department"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_ticket_status",
            "description": "Updates the status, assigned technician, or resolution notes for an existing support ticket.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer", "description": "The numeric ID of the ticket to update"},
                    "status": {"type": "string", "enum": ["Open", "In Progress", "Resolved", "Closed"]},
                    "assigned_to": {"type": "string", "description": "Name of technician assigned"},
                    "resolution_notes": {"type": "string", "description": "Notes detailing work done or resolution"}
                },
                "required": ["ticket_id", "status"]
            }
        }
    }
]

SYSTEM_PROMPT = """You are Aegis, the Enterprise AI Support Coordinator and Tech Assistant for Acme Corp.
Assist both Employees reporting issues and Support Technicians managing tickets.
- Keep responses concise, professional, and clear.
- For new incident reports: call `create_internal_ticket`. For High/CRITICAL issues, also call `dispatch_on_call_staff`.
- For ticket updates requested by technicians: call `update_ticket_status`.
"""

def chat_with_aegis(user_message: str, model_name=DEFAULT_MODEL, role_context="employee"):
    role_prefix = "[Mode: Employee Support Request] " if role_context == "employee" else "[Mode: Support Tech Co-Pilot] "
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": role_prefix + user_message}
    ]
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )
    except Exception as e:
        return f"Error communicating with local AI model: {str(e)}"
    
    msg = response.choices[0].message
    
    if msg.tool_calls:
        tool_actions_taken = []
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in msg.tool_calls
            ]
        })
        
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments) if isinstance(tool_call.function.arguments, str) else tool_call.function.arguments
            except Exception:
                args = {}
                
            if func_name == "create_internal_ticket":
                if "caller_name" not in args:
                    args["caller_name"] = "Employee"
                if "department" not in args:
                    args["department"] = "General"
                result = create_internal_ticket(**args)
                res_obj = json.loads(result)
                tool_actions_taken.append(f"Ticket #{res_obj.get('ticket_id')} created ({res_obj.get('priority')} priority).")
            elif func_name == "dispatch_on_call_staff":
                result = dispatch_on_call_staff(**args)
                res_obj = json.loads(result)
                if res_obj.get("dispatched"):
                    tool_actions_taken.append(f"Dispatched {res_obj.get('staff_name')} ({res_obj.get('phone')}).")
                else:
                    tool_actions_taken.append(f"On-call dispatch alert triggered for {args.get('department')}.")
            elif func_name == "update_ticket_status":
                result = update_ticket_status(**args)
                res_obj = json.loads(result)
                if res_obj.get("status") == "success":
                    tool_actions_taken.append(f"Ticket #{res_obj.get('ticket_id')} updated to '{res_obj.get('new_status')}' (Assigned: {res_obj.get('assigned_to')}).")
                else:
                    tool_actions_taken.append(f"Failed to update ticket: {res_obj.get('message')}")
            else:
                result = json.dumps({"error": "Unknown tool"})
                
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
            
        try:
            final_resp = client.chat.completions.create(model=model_name, messages=messages)
            content = final_resp.choices[0].message.content
            if content and content.strip():
                return content
        except Exception as e:
            print(f"Error in final response generation: {e}")
            
        if tool_actions_taken:
            return "I have processed your request:\n" + "\n".join(f"• {action}" for action in tool_actions_taken)
        return "Issue logged and actions processed in local database."
    else:
        return msg.content or "How can I assist you with your IT, Facilities, or Security issue?"


if __name__ == "__main__":
    print("Testing Aegis Agent...")
    res = chat_with_aegis("Server Room B AC unit failed and temperature is hitting 85 degrees!")
    print("Aegis Response:", res)

