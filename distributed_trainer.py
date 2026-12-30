import horovod.tensorflow as hvd

hvd.init()
strategy = tf.distribute.MirroredStrategy()

with strategy.scope():
    model = build_model()
    model.fit(train_dataset, epochs=100, callbacks=[hvd.callbacks.BroadcastGlobalVariablesCallback(0)])