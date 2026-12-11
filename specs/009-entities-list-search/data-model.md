# Data model: Text search on the entity list

No change. No table, column, index, constraint or migration is added or altered.

`Entity.name`, `Entity.description` and `Entity.origin` are read by the new filter. They already have trigram indexes (`ix_entity_name_trgm`, `ix_entity_description_trgm`, `ix_entity_origin_trgm`, spec 003), so the same `ILIKE` predicate is index-assisted for terms of 3 or more characters, as for `/entities/search`.
