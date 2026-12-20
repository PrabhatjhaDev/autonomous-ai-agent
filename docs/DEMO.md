# Demo

## Run
`ash
uvicorn app.main:app --reload
`

## Sample request
POST /tasks/run
`json
{"goal":"Research MQTT and calculate 25*4","max_steps":6}
`

## Expected behavior
- Agent plans steps (research, calculator, synthesize)
- Returns structured step trace and final answer
- Stores run in memory.json
