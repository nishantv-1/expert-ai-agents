import {
  ArgumentMetadata,
  BadRequestException,
  PipeTransform,
} from "@nestjs/common";

export class BodyObjectPipe implements PipeTransform<unknown, unknown> {
  transform(value: unknown, metadata: ArgumentMetadata): unknown {
    if (
      metadata.type === "body" &&
      (value === null || typeof value !== "object" || Array.isArray(value))
    ) {
      throw new BadRequestException("Request body must be a JSON object");
    }
    return value;
  }
}
