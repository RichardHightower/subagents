# Test Diagrams - Mermaid Showcase

This document contains various types of Mermaid diagrams for testing the conversion pipeline.

## 1. Flowchart Examples

### Basic Flowchart

```mermaid
flowchart TD
    A[Start] --> B{Is it working?}
    B -->|Yes| C[Great!]
    B -->|No| D[Fix it]
    D --> B
    C --> E[End]
```

### Complex Flowchart with Subgraphs

```mermaid
flowchart LR
    subgraph Production
        P1[Web Server] --> P2[App Server]
        P2 --> P3[(Database)]
    end
    
    subgraph Development
        D1[Local Server] --> D2[Test DB]
    end
    
    D1 -.->|Deploy| P1
    D2 -.->|Migrate| P3
```

## 2. Sequence Diagrams

### Simple Sequence

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Database
    
    User->>API: Request Data
    API->>Database: Query
    Database-->>API: Results
    API-->>User: Response
```

### Sequence with Loops and Notes

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant Cache
    
    Note over Client,Server: Authentication Flow
    
    Client->>Server: Login Request
    activate Server
    Server->>Cache: Check Session
    
    alt Session Valid
        Cache-->>Server: Session Data
        Server-->>Client: Welcome Back
    else Session Invalid
        Server->>Server: Validate Credentials
        loop Retry up to 3 times
            Server->>Cache: Store Session
        end
        Server-->>Client: New Session
    end
    deactivate Server
```

## 3. Class Diagrams

### Basic Class Diagram

```mermaid
classDiagram
    class Animal {
        +String name
        +int age
        +makeSound()
    }
    
    class Dog {
        +String breed
        +bark()
        +wagTail()
    }
    
    class Cat {
        +String color
        +meow()
        +purr()
    }
    
    Animal <|-- Dog
    Animal <|-- Cat
```

### Complex Class Relationships

```mermaid
classDiagram
    class Order {
        +String orderId
        +Date orderDate
        +calculateTotal()
    }
    
    class Customer {
        +String customerId
        +String name
        +String email
        +placeOrder()
    }
    
    class Product {
        +String productId
        +String name
        +float price
        +checkStock()
    }
    
    class OrderItem {
        +int quantity
        +float subtotal
        +applyDiscount()
    }
    
    Customer "1" --> "*" Order : places
    Order "1" --> "*" OrderItem : contains
    OrderItem "*" --> "1" Product : references
```

## 4. State Diagrams

### Simple State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Processing: Start Task
    Processing --> Success: Complete
    Processing --> Error: Fail
    Success --> [*]
    Error --> Idle: Retry
    Error --> [*]: Give Up
```

### Complex State with Nested States

```mermaid
stateDiagram-v2
    [*] --> PowerOff
    
    PowerOff --> PowerOn: Press Power
    PowerOn --> PowerOff: Press Power
    
    state PowerOn {
        [*] --> Booting
        Booting --> Ready
        Ready --> Running
        
        state Running {
            [*] --> Normal
            Normal --> Turbo: Boost
            Turbo --> Normal: Throttle
        }
        
        Running --> Ready: Pause
    }
```

## 5. Entity Relationship Diagrams

### Database Schema

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : includes
    
    CUSTOMER {
        int customer_id PK
        string name
        string email
        string phone
    }
    
    ORDER {
        int order_id PK
        int customer_id FK
        date order_date
        float total
    }
    
    ORDER_ITEM {
        int item_id PK
        int order_id FK
        int product_id FK
        int quantity
        float price
    }
    
    PRODUCT {
        int product_id PK
        string name
        string category
        float unit_price
        int stock
    }
```

## 6. Gantt Charts

### Project Timeline

```mermaid
gantt
    title Project Development Timeline
    dateFormat YYYY-MM-DD
    section Planning
    Requirements Analysis   :a1, 2024-01-01, 10d
    Design Phase           :a2, after a1, 15d
    
    section Development
    Backend Development    :b1, after a2, 30d
    Frontend Development   :b2, after a2, 25d
    Integration           :b3, after b1, 10d
    
    section Testing
    Unit Testing          :c1, after b2, 5d
    Integration Testing   :c2, after b3, 7d
    UAT                  :c3, after c2, 5d
    
    section Deployment
    Production Deploy     :d1, after c3, 2d
    Monitoring Setup     :d2, after d1, 3d
```

## 7. Pie Charts

### Market Share Distribution

```mermaid
pie title Browser Market Share 2024
    "Chrome" : 65
    "Safari" : 18
    "Firefox" : 8
    "Edge" : 5
    "Other" : 4
```

## 8. Git Graph

### Branch Strategy

```mermaid
gitGraph
    commit
    commit
    branch develop
    checkout develop
    commit
    commit
    branch feature-1
    checkout feature-1
    commit
    commit
    checkout develop
    merge feature-1
    checkout main
    merge develop
    commit
    branch hotfix
    checkout hotfix
    commit
    checkout main
    merge hotfix
    checkout develop
    merge hotfix
```

## 9. Journey Map

### User Experience Flow

```mermaid
journey
    title Customer Shopping Journey
    section Discovery
      Visit Website: 5: Customer
      Browse Products: 4: Customer
      Read Reviews: 3: Customer
    section Purchase
      Add to Cart: 5: Customer
      Checkout: 3: Customer
      Payment: 2: Customer
    section Post-Purchase
      Receive Order: 5: Customer
      Leave Review: 4: Customer
      Recommend: 5: Customer
```

## 10. Quadrant Chart

### Priority Matrix

```mermaid
quadrantChart
    title Task Priority Matrix
    x-axis Low Effort --> High Effort
    y-axis Low Impact --> High Impact
    quadrant-1 Quick Wins
    quadrant-2 Major Projects
    quadrant-3 Fill Ins
    quadrant-4 Time Wasters
    Fix Bug: [0.3, 0.7]
    New Feature: [0.8, 0.9]
    Documentation: [0.2, 0.3]
    Refactoring: [0.6, 0.6]
    Code Review: [0.3, 0.5]
    Optimization: [0.7, 0.8]
```

## Testing Notes

This document is designed to test:
1. Multiple diagram types
2. Various complexity levels
3. Different syntax features
4. UTF-8 character handling
5. Image embedding in PDF/Word
6. Proper diagram numbering and organization

Each diagram should be extracted, converted to PNG, and properly embedded in the final PDF and Word documents.