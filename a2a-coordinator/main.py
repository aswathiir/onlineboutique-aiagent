import asyncio
import json
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from flask import Flask, request, jsonify
import aiohttp
import logging

@dataclass
class AgentCapability:
    name: str
    description: str
    endpoints: List[str]
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]

@dataclass 
class AgentRegistration:
    agent_id: str
    agent_name: str
    base_url: str
    capabilities: List[AgentCapability]
    health_endpoint: str
    version: str

class A2ACoordinator:
    def __init__(self):
        self.registered_agents: Dict[str, AgentRegistration] = {}
        self.active_sessions: Dict[str, Dict] = {}
        
    async def register_agent(self, registration: AgentRegistration) -> bool:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{registration.base_url}/{registration.health_endpoint}") as response:
                    if response.status == 200:
                        self.registered_agents[registration.agent_id] = registration
                        logging.info(f"Agent {registration.agent_id} registered successfully")
                        return True
            return False
        except Exception as e:
            logging.error(f"Failed to register agent {registration.agent_id}: {e}")
            return False
    
    async def coordinate_request(self, user_id: str, request_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        session_id = f"{user_id}_{request_type}_{asyncio.get_event_loop().time()}"
        
        if request_type == "enhanced_search":
            return await self._coordinate_search(session_id, payload)
        elif request_type == "cart_intelligence":
            return await self._coordinate_cart(session_id, payload)
        elif request_type == "recommendation_boost":
            return await self._coordinate_recommendations(session_id, payload)
        else:
            return {"error": "Unknown request type"}
    
    async def _coordinate_search(self, session_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        search_agent = self.registered_agents.get("search_intelligence_agent")
        personalization_agent = self.registered_agents.get("personalization_agent")
        
        if not search_agent:
            return {"error": "Search intelligence agent not available"}
        
        try:
            async with aiohttp.ClientSession() as session:
                search_result = await self._call_agent(session, search_agent, "enhance_search", payload)
                
                if personalization_agent and payload.get("user_id"):
                    personalization_data = await self._call_agent(
                        session, personalization_agent, "personalize_results", 
                        {"user_id": payload["user_id"], "search_results": search_result}
                    )
                    search_result.update(personalization_data)
                
                return search_result
                
        except Exception as e:
            logging.error(f"Search coordination failed: {e}")
            return {"error": str(e)}
    
    async def _coordinate_cart(self, session_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        cart_agent = self.registered_agents.get("cart_intelligence_agent")
        pricing_agent = self.registered_agents.get("pricing_optimization_agent")
        
        results = {}
        
        if cart_agent:
            try:
                async with aiohttp.ClientSession() as session:
                    cart_analysis = await self._call_agent(session, cart_agent, "analyze_cart", payload)
                    results["cart_analysis"] = cart_analysis
                    
                    if pricing_agent and cart_analysis.get("items"):
                        pricing_opts = await self._call_agent(
                            session, pricing_agent, "optimize_pricing",
                            {"cart_data": cart_analysis}
                        )
                        results["pricing_optimizations"] = pricing_opts
                        
            except Exception as e:
                logging.error(f"Cart coordination failed: {e}")
                results["error"] = str(e)
        
        return results
    
    async def _call_agent(self, session: aiohttp.ClientSession, agent: AgentRegistration, 
                         action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{agent.base_url}/process"
        request_data = {
            "action": action,
            "payload": payload,
            "requesting_agent": "a2a_coordinator"
        }
        
        async with session.post(url, json=request_data) as response:
            if response.status == 200:
                return await response.json()
            else:
                raise Exception(f"Agent call failed with status {response.status}")

app = Flask(__name__)
coordinator = A2ACoordinator()

@app.route('/agents/register', methods=['POST'])
def register_agent():
    try:
        data = request.json
        registration = AgentRegistration(**data)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        success = loop.run_until_complete(coordinator.register_agent(registration))
        
        if success:
            return jsonify({"status": "registered", "agent_id": registration.agent_id})
        else:
            return jsonify({"error": "Registration failed"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/coordinate', methods=['POST'])
def coordinate_request():
    try:
        data = request.json
        user_id = data.get('user_id', 'anonymous')
        request_type = data.get('request_type')
        payload = data.get('payload', {})
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(coordinator.coordinate_request(user_id, request_type, payload))
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/agents/list', methods=['GET'])
def list_agents():
    return jsonify({
        "registered_agents": [asdict(agent) for agent in coordinator.registered_agents.values()],
        "total_agents": len(coordinator.registered_agents)
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
