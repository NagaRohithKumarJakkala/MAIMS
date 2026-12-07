# Multi-Agent Inventory Management System --- Project Tracker

> **Project goal:** Build an autonomous, formally verified multi-agent
> inventory management system that tracks stock, forecasts demand,
> recommends replenishment, coordinates suppliers and warehouses, and
> prevents invalid actions.
>
> **Tracking rule:** Check an item only when it is implemented, tested,
> and demonstrated. Use the Notes / Evidence columns to record links,
> screenshots, test results, or decisions.

## 1. Project overview

  -----------------------------------------------------------------------
  Field                               Details
  ----------------------------------- -----------------------------------
  Project name                        Autonomous, Formally Verified
                                      Multi-Agent Inventory Management
                                      System

  Project type                        Software-only prototype

  Target prototype duration           6 months

  Primary users                       Inventory managers, procurement
                                      teams, warehouse managers

  Core differentiator                 Coordinated AI agents with a formal
                                      verification layer

  Current status                      Not started

  Project repository                  *Add link*

  Project owner / team                *Add names*

  Last updated                        *YYYY-MM-DD*
  -----------------------------------------------------------------------

## 2. Scope and priorities

### MVP --- must-have

-   [ ] Real-time inventory records and stock movement tracking
-   [ ] Product, SKU, category, supplier, and warehouse management
-   [ ] Low-stock thresholds, reorder points, and safety-stock
    configuration
-   [ ] Demand forecasting from historical sales / usage data
-   [ ] Replenishment recommendations with quantity and rationale
-   [ ] Supplier comparison using price, lead time, and reliability
-   [ ] Purchase-order creation with human approval
-   [ ] Multi-agent orchestration and auditable agent hand-offs
-   [ ] Formal verification of stock, budget, authorization, and
    duplicate-order constraints
-   [ ] Dashboard for stock levels, alerts, forecasts, and pending
    approvals
-   [ ] End-to-end demo using a realistic synthetic dataset

### Stretch goals

-   [ ] Multi-warehouse stock transfer optimization
-   [ ] Expiry / batch tracking and FEFO dispatch recommendations
-   [ ] Anomaly detection for unusual stock movements
-   [ ] What-if simulation for demand spikes and supplier delays
-   [ ] Natural-language inventory assistant
-   [ ] Supply-chain disruption / supplier-risk prediction
-   [ ] ERP or external procurement API integration

## 3. Functional modules

  ------------------------------------------------------------------------------------
  Module           Expected               Priority Status      Owner       Evidence /
                   capability                                              notes
  ---------------- ---------------- -------------- ----------- ----------- -----------
  Inventory        Products, stock            Must Not started             
  management       levels,                                                 
                   receipts,                                               
                   dispatches,                                             
                   adjustments                                             

  Warehouse        Locations,               Should Not started             
  management       transfers, stock                                        
                   allocation                                              

  Demand           Predict demand             Must Not started             
  forecasting      and explain                                             
                   forecast drivers                                        

  Procurement      Reorder                    Must Not started             
                   suggestions and                                         
                   purchase-order                                          
                   workflow                                                

  Supplier         Compare cost,              Must Not started             
  management       lead time, and                                          
                   reliability                                             

  Alerts and       Low stock,               Should Not started             
  anomalies        overstock,                                              
                   expiry, unusual                                         
                   movements                                               

  Analytics        Inventory,                 Must Not started             
  dashboard        procurement, and                                        
                   forecast KPIs                                           

  What-if          Simulate demand           Could Not started             
  simulation       and supply                                              
                   disruptions                                             

  Conversational   Answer questions          Could Not started             
  assistant        using inventory                                         
                   data                                                    
  ------------------------------------------------------------------------------------

## 4. Multi-agent system tracker

  -----------------------------------------------------------------------------------------
  Agent          Responsibilities   Inputs         Outputs /        Status      Tests /
                                                   actions                      evidence
  -------------- ------------------ -------------- ---------------- ----------- -----------
  Orchestrator   Break down         User request,  Task plan, agent Not started 
  Agent          requests, delegate system state   messages,                    
                 tasks, coordinate                 workflow state               
                 workflow, handle                                               
                 failures                                                       

  Inventory      Read and update    Product and    Inventory state, Not started 
  Agent          stock; track stock transaction    stock alerts                 
                 movements          data                                        

  Forecasting    Forecast future    Historical     Forecasts,       Not started 
  Agent          demand and         demand,        confidence /                 
                 uncertainty        seasonality,   error metrics                
                                    promotions                                  

  Procurement    Calculate reorder  Forecast,      Replenishment    Not started 
  Agent          quantity and       stock, lead    proposal / draft             
                 prepare purchase   time, budget   PO                           
                 orders                                                         

  Supplier Agent Evaluate and rank  Supplier       Supplier         Not started 
                 suppliers          prices, lead   recommendation               
                                    times,         and rationale                
                                    reliability                                 

  Warehouse      Recommend          Warehouse      Transfer /       Not started 
  Agent          transfers and      stock, demand, allocation                   
                 stock allocation   capacity       proposal                     

  Anomaly Agent  Detect suspicious  Stock movement Anomaly alerts   Not started 
                 or unexpected      history,       and explanations             
                 inventory activity expected                                    
                                    patterns                                    
  -----------------------------------------------------------------------------------------

### Agent design checklist

-   [ ] Define each agent's single responsibility and permitted tools
-   [ ] Define typed input and output schemas
-   [ ] Define shared state and source of truth
-   [ ] Define message format and hand-off protocol
-   [ ] Add timeouts, retries, and failure handling
-   [ ] Prevent agents from directly bypassing approval / verification
-   [ ] Log prompts, tool calls, decisions, and outcomes
-   [ ] Add human approval for consequential actions
-   [ ] Test conflicting recommendations and agent failures

## 5. Formal verification and safety rules

Record each rule as an executable invariant or precondition. Test both
valid and invalid cases.

  -------------------------------------------------------------------------------
  ID          Rule /        Where         Positive     Negative test  Status
              invariant     enforced      test                        
  ----------- ------------- ------------- ------------ -------------- -----------
  FV-01       Inventory     Stock update  Valid        Dispatch more  Not started
              quantity must / transaction dispatch     than available 
              never become                succeeds     stock is       
              negative                                 rejected       

  FV-02       Purchase      Procurement   Approved PO  Unapproved PO  Not started
              orders        workflow      proceeds     is blocked     
              require                                                 
              authorized                                              
              approval                                                
              before                                                  
              submission                                              

  FV-03       Purchase      PO validation PO within    PO above       Not started
              amount must                 budget       budget is      
              not exceed                  passes       blocked        
              the                                                     
              applicable                                              
              budget                                                  

  FV-04       A transfer    Transfer      Valid        Transfer       Not started
              requires      workflow      transfer     exceeding      
              sufficient                  succeeds     source stock   
              stock at the                             is rejected    
              source                                                  
              warehouse                                               

  FV-05       A request     Idempotency / Retry        Duplicate PO   Not started
              must not      PO service    returns      creation is    
              create                      existing     prevented      
              duplicate                   result                      
              purchase                                                
              orders                                                  

  FV-06       Expired stock Batch /       Valid batch  Expired batch  Not started
              must not be   dispatch      can be       is blocked     
              dispatched    validation    dispatched                  

  FV-07       Every stock   Inventory     Authorized   Unattributed   Not started
              change must   service       adjustment   change is      
              have an                     is logged    rejected or    
              authorized,                              flagged        
              auditable                                               
              transaction                                             
  -------------------------------------------------------------------------------

### Verification implementation

-   [ ] Define system states and transitions
-   [ ] Write invariants and preconditions in a machine-checkable form
-   [ ] Select verification approach (e.g., Z3 constraints and/or TLA+
    model checking)
-   [ ] Connect verification checks to the action execution boundary
-   [ ] Return clear explanations when a proposed action is rejected
-   [ ] Add property-based tests for critical constraints
-   [ ] Test concurrent updates and race conditions
-   [ ] Save verification results and traces for the final demonstration

## 6. Six-month implementation roadmap

  ----------------------------------------------------------------------------
  Month          Milestone      Deliverables     Status         Completion
                                                                date
  -------------- -------------- ---------------- -------------- --------------
  1              Foundation     Requirements,    Not started    
                                architecture,                   
                                database schema,                
                                API skeleton,                   
                                inventory CRUD                  
                                and dashboard                   

  2              Inventory      Stock movement   Not started    
                 intelligence   workflows,                      
                                synthetic data,                 
                                demand                          
                                forecasting                     
                                baseline and                    
                                evaluation                      

  3              Procurement    Reorder          Not started    
                 workflow       calculation,                    
                                supplier                        
                                scoring, draft                  
                                purchase orders                 
                                and approval                    
                                flow                            

  4              Multi-agent    Agent            Not started    
                 coordination   definitions,                    
                                orchestration,                  
                                tool                            
                                integration,                    
                                state management                
                                and audit logs                  

  5              Formal         Invariants,      Not started    
                 verification   solver / model                  
                                checks,                         
                                execution                       
                                guards, negative                
                                tests and                       
                                failure handling                

  6              Integration    End-to-end       Not started    
                 and demo       testing, what-if                
                                scenario,                       
                                documentation,                  
                                deployment and                  
                                final                           
                                presentation                    
  ----------------------------------------------------------------------------

## 7. Technical stack and setup

  Layer                 Proposed technology                  Decision / version   Status
  --------------------- ------------------------------------ -------------------- ---------
  Frontend              React + Vite                                              In progress
  Backend               Python + FastAPI                                          In progress
  Database              PostgreSQL + Alembic                                      In progress
  Agent orchestration   LangGraph or custom orchestrator                          Pending
  LLM                   Hosted or open-source model                               Pending
  Forecasting           XGBoost / Prophet / baseline model                        Pending
  Formal verification   Z3 and/or TLA+                                            Pending
  Messaging / jobs      Redis or RabbitMQ (if needed)                             Pending
  Deployment            Docker                                                    Pending
  Observability         Structured logs, traces, metrics                          Pending

## 8. Data requirements

-   [ ] Product master data: SKU, name, category, unit, cost, selling
    price
-   [ ] Inventory snapshots by warehouse and location
-   [ ] Stock movement history: receipt, dispatch, adjustment, transfer
-   [ ] Historical demand / sales data with timestamps
-   [ ] Supplier data: price, lead time, reliability, minimum order
    quantity
-   [ ] Purchase orders and approval history
-   [ ] Optional batch, expiry, and promotion data
-   [ ] Document data dictionary, assumptions, and synthetic-data
    generation method

**Dataset source / link:** *Add here*

**Known data limitations:** *Add here*

### Local PostgreSQL with Docker Compose

1. Copy `.env.example` to `.env` and set a local database password.
2. Start PostgreSQL with `docker compose up -d`.
3. Wait until `docker compose ps` reports the database as healthy.
4. Install Python dependencies, then run `alembic upgrade head` with
   `DATABASE_URL` set to
   `postgresql+psycopg://<POSTGRES_USER>:<POSTGRES_PASSWORD>@localhost:<POSTGRES_PORT>/<POSTGRES_DB>`.
   URL-encode special characters in the password.
5. Stop the container with `docker compose down`. The named volume preserves
   database data; `docker compose down -v` removes it.

### Database schema baseline

-   [ ] Start PostgreSQL locally with Docker Compose and verify readiness
-   [ ] Initial Alembic migration for core inventory and procurement tables
    (`categories`, `products`, `suppliers`, `supplier_products`, `warehouses`,
    `inventory_balances`, `stock_movements`, `purchase_orders`,
    `purchase_order_lines`, `purchase_order_approvals`, and `audit_events`)
-   [ ] Apply and verify the migration against PostgreSQL
-   [ ] Add forecasting and agent workflow tables in later migrations

The migration setup is PostgreSQL + Alembic. The first FastAPI backend
increment exposes reference-data CRUD and inventory/stock-movement APIs;
procurement workflows and agent functions remain out of scope.

### Backend quick start

-   `docker compose up --build` starts PostgreSQL, applies migrations from
     the API container, and serves the React frontend at `http://localhost:3000`.
-   Open `http://localhost:3000/docs` for the interactive API reference.
-   `GET /api/v1/health` checks database connectivity.
-   To run the API outside Docker, install `requirements.txt`, set the
    database variables from `.env`, apply `alembic upgrade head`, then run
    `uvicorn app.main:app --reload`.
-   The React development server can be run with `cd frontend && npm install &&
     npm run dev`; it proxies API requests to `http://localhost:8000`.

## 9. Evaluation metrics

  ----------------------------------------------------------------------------
  Area           Metric           Target /       Actual         Notes
                                  baseline                      
  -------------- ---------------- -------------- -------------- --------------
  Forecasting    MAE / RMSE /     To define                     
                 MAPE (choose                                   
                 appropriate                                    
                 metric)                                        

  Inventory      Stockout rate    To define                     

  Inventory      Excess /         To define                     
                 obsolete stock                                 

  Procurement    Replenishment    To define                     
                 recommendation                                 
                 quality                                        

  Supplier       On-time delivery To define                     
                 / supplier                                     
                 ranking quality                                

  Agents         Task completion  To define                     
                 rate                                           

  Agents         Tool-call        To define                     
                 failure rate                                   

  Verification   Critical         **0**                         
                 invariant                                      
                 violations                                     
                 reaching                                       
                 execution                                      

  Verification   Positive and     To define                     
                 negative test                                  
                 coverage                                       

  System         API latency /    To define                     
                 workflow                                       
                 duration                                       
  ----------------------------------------------------------------------------

## 10. End-to-end acceptance scenarios

-   [ ] **Low-stock replenishment:** Stock falls below reorder point;
    system proposes a quantity, selects a supplier, verifies
    constraints, and requests approval.
-   [ ] **Demand spike:** Forecasting detects increased demand;
    procurement recalculates the reorder recommendation.
-   [ ] **Budget violation:** Proposed purchase exceeds budget;
    verification blocks execution and explains why.
-   [ ] **Insufficient stock transfer:** Warehouse transfer exceeds
    available source stock; transaction is rejected.
-   [ ] **Duplicate request:** Repeated request does not create a second
    purchase order.
-   [ ] **Expired batch:** Dispatch of expired stock is blocked.
-   [ ] **Supplier delay:** System identifies risk and recommends an
    alternative supplier or allocation plan.
-   [ ] **Agent failure:** A failed or unavailable agent does not cause
    an unsafe partial transaction.

## 11. Weekly progress log

Copy this section for each week.

### Week of YYYY-MM-DD

**Planned** - \[ \]

**Completed** - \[ \]

**In progress** - \[ \]

## **Blockers / risks**

## **Decisions made**

## **Evidence / demo links**

**Next week's priorities** 1. 2. 3.

## 12. Risks and open decisions

  ------------------------------------------------------------------------------
  Risk / decision   Impact         Mitigation /    Owner          Status
                                   next action                    
  ----------------- -------------- --------------- -------------- --------------
  Forecast quality  Medium         Document                       Open
  is limited by                    assumptions;                   
  synthetic data                   evaluate on                    
                                   held-out data                  

  Agents may        High           Central shared                 Open
  produce                          state, schemas,                
  inconsistent                     validation and                 
  recommendations                  audit logs                     

  LLM output may be High           Use structured                 Open
  unreliable                       outputs;                       
                                   validate all                   
                                   tool arguments                 
                                   and actions                    

  Concurrent stock  High           Database                       Open
  updates may cause                transactions,                  
  overselling                      locking /                      
                                   concurrency                    
                                   tests,                         
                                   invariants                     

  Formal            High           Enforce checks                 Open
  verification may                 at the service                 
  be disconnected                  boundary before                
  from execution                   committing                     
                                   actions                        

  Scope becomes too Medium         Complete MVP                   Open
  large                            before stretch                 
                                   goals                          
  ------------------------------------------------------------------------------

## 13. Final demo checklist

-   [ ] Show current inventory across at least two warehouses
-   [ ] Trigger a demand forecast and explain the result
-   [ ] Show agents collaborating on a replenishment proposal
-   [ ] Show supplier comparison and purchase-order draft
-   [ ] Show a valid action passing verification
-   [ ] Show an invalid action being blocked with a clear explanation
-   [ ] Show audit trail: request, agent decisions, verification,
    approval, execution
-   [ ] Present evaluation metrics and known limitations
-   [ ] Provide setup instructions and reproducible demo data

------------------------------------------------------------------------

## Status legend

-   **Not started** --- work has not begun
-   **In progress** --- implementation is underway
-   **Blocked** --- waiting on a dependency or decision
-   **Testing** --- implemented and being validated
-   **Done** --- tested and demonstrated
-   **Deferred** --- intentionally moved out of the current scope

**Project principle:** AI agents recommend and coordinate; deterministic
business logic and formal verification guard consequential state
changes.
