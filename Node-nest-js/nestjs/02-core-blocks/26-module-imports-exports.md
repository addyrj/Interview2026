# 26. Module Imports + Exports

## Concept

Imports expose a module's exported providers to the importer. Exports declare the interface available to other modules.

## Interview practice

Diagnose a resolution error when the provider exists but its owner never exports it.

[Reference](https://docs.nestjs.com/modules)

## Module wiring example

Add these classes to a Nest project. `InventoryService` is registered once and exported by its owner. If you remove `exports`, Nest should fail to resolve the service when constructing `OrdersService`.

```typescript
import { Injectable, Module } from '@nestjs/common';

@Injectable()
class InventoryService {
  available(): number {
    return 10;
  }
}

@Module({
  providers: [InventoryService],
  exports: [InventoryService],
})
class InventoryModule {}

@Injectable()
class OrdersService {
  constructor(private readonly inventory: InventoryService) {}

  canFill(quantity: number): boolean {
    return quantity > 0 && this.inventory.available() >= quantity;
  }
}

@Module({
  imports: [InventoryModule],
  providers: [OrdersService],
})
export class OrdersModule {}
```
