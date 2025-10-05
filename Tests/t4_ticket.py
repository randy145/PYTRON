import pos_core
techs = pos_core.list_technicians()
tech_id = techs[0]["id"] if techs else None
tid = pos_core.create_service_ticket("Juan", "Custom PC", "No display", tech_id)
print("ticket id:", tid, pos_core.get_ticket(tid))
pos_core.update_service_status(tid, "diagnosing")
print("updated:", pos_core.get_ticket(tid))